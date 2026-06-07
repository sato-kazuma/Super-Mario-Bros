"""
level_manager.py — Gestione del livello corrente.

Responsabilità:
- Parsing della tilemap testuale → oggetti Tile/Block
- Spawn di nemici e item
- Update di tutti gli oggetti del livello
- Fornitura dei solid_rects per la fisica
- Rendering (tiles → entità → effetti)
- Rilevazione fine livello (bandiera)
"""

import pygame
from typing import List, Tuple, Optional

from ..core.camera import Camera
from ..core.asset_manager import AssetManager
from ..core.audio_manager import AudioManager
from ..entities.mario import MarioState
from ..core.debug_logger import dbg, section
from ..settings import (
    TILE_SIZE, TileType, EntityType,
    COLOR_SKY, BASE_WIDTH, BASE_HEIGHT
)
from .tiles import (
    BaseTile, GroundTile, BrickBlock, QuestionBlock,
    Pipe, FlagPole, CastleDecor, CastleBrick, BridgeTile, AxeTile,
)
from .levels import get_level, get_next_level, GROUND_ROW
from ..entities.enemies import (
    Goomba, KoopaTroopa, PiranhaPlant,
    Spiny, CheepCheep, Blooper, Paratroopa, BulletBill,
    Bowser, BowserFireball,
)
from ..entities.items import (
    Coin, Mushroom, Mushroom1UP, FireFlower, Star,
    FloatingText, StarBurst, PoofEffect,
)

# Colore cielo per tipo di livello
_SKY_COLORS = {
    "theme_overworld":   (92, 148, 252),
    "theme_underground": (0,   0,   0),
    "theme_castle":      (0,   0,   0),
    "theme_underwater":  (0,  80, 152),
    "theme_hurry":       (92, 148, 252),
}


class LevelManager:
    """
    Carica e gestisce un livello completo.

    Utilizzo:
        lm = LevelManager()
        lm.load(world=1, level=1)
        lm.update(dt, mario, camera)
        lm.draw(surface, camera)
    """

    def __init__(self):
        self._tiles:       List[BaseTile]       = []
        self._enemies:     list                  = []
        self._items:       list                  = []
        self._float_texts: List[FloatingText]    = []
        self._effects:     list                  = []   # StarBurst, ecc.
        self._decorations: list                  = []   # CastleDecor, ecc.
        self._camera:      Optional[Camera]      = None
        self._data:        dict                  = {}
        self._level_w:     int                   = 0
        self._level_h:     int                   = 0
        self.world:        int                   = 1
        self.level:        int                   = 1
        self.completed:    bool                  = False
        self.time_up:      bool                  = False
        self._flagpole:    Optional[FlagPole]    = None
        self._timer:       float                 = 400.0
        self._sky_color:   tuple                 = COLOR_SKY
        self._background:  Optional[pygame.Surface] = None

        # Warp system
        self.warp_triggered: bool = False       # True quando Mario entra in un tubo
        self.warp_dest:      dict = {}          # {"world":W,"level":L,"col":C} o {"col":C,"row":R}
        self._warp_timer:    int  = 0           # frame di animazione discesa nel tubo
        self._warp_mario_y_start: float = 0.0
        self._warp_mario:    object = None

        # Cannoni attivi (sparano BulletBill)
        self._cannons:   list = []    # lista di dict {x, y, timer, interval, direction}

        # Bowser fireballs in coda
        self._bowser_fireballs: list = []

    # ------------------------------------------------------------------
    # Caricamento livello
    # ------------------------------------------------------------------

    def load(self, world: int, level: int) -> Camera:
        """
        Carica i dati del livello e crea tutti gli oggetti.
        Restituisce una Camera configurata per il livello.
        """
        self.world      = world
        self.level      = level
        self.completed  = False
        self.time_up    = False
        self._tiles     = []
        self._enemies   = []
        self._items     = []
        self._float_texts = []
        self._effects     = []
        self._flagpole    = None     # reset CRITICO: evita "world clear" immediato al cambio livello
        self._axe         = None   # riferimento all'ascia (solo livelli castello)
        self._decorations = []
        self._spawn_pool: list = []  # nemici non ancora spawnati
        self.warp_triggered   = False
        self.warp_dest        = {}
        self._warp_timer      = 0
        self._cannons         = []
        self._bowser_fireballs = []

        data = get_level(world, level)
        self._data = data
        self._timer = float(data.get("time", 400))

        tile_rows = data["tiles"]
        self._level_h = len(tile_rows)
        self._level_w = max(len(r) for r in tile_rows)

        # Colore cielo
        music = data.get("music", "theme_overworld")
        self._sky_color = _SKY_COLORS.get(music, COLOR_SKY)

        # Crea tiles dal testo (passa anche i warp pipe)
        warp_pipes = {wp["col"]: wp for wp in data.get("warp_pipes", [])}
        self._parse_tiles(tile_rows, data.get("specials", []), warp_pipes)

        # Cannoni dall'entity list (tipo CANNON)
        self._cannons = []
        for e in data.get("entities", []):
            if e.get("type") == EntityType.CANNON:
                self._cannons.append({
                    "x": e["col"] * TILE_SIZE,
                    "y": e["row"] * TILE_SIZE,
                    "timer": e.get("start_delay", 60),
                    "interval": e.get("interval", 180),
                    "direction": e.get("direction", -1),
                })

        # Mette le entità nella pool (lazy spawn), escludi CANNON
        self._spawn_pool = [e for e in data.get("entities", [])
                            if e.get("type") != EntityType.CANNON]

        # Decorazioni (castello, ecc.) da level_data
        for dec in data.get("decorations", []):
            col = dec.get("col", 0)
            row = dec.get("row", GROUND_ROW)
            small = dec.get("small", False)
            self._decorations.append(CastleDecor(col, row, small=small))

        # Sfondo (immagine pre-renderizzata)
        assets = AssetManager()
        self._background = assets.get_background(world, level)

        # Camera
        cam = Camera(self._level_w * TILE_SIZE, self._level_h * TILE_SIZE)
        self._camera = cam
        return cam

    def _parse_tiles(self, tile_rows, specials, warp_pipes=None):
        """Converte la tilemap testuale in oggetti Tile."""
        special_map = {(s["col"], s["row"]): s.get("contains", EntityType.COIN)
                       for s in specials}
        warp_pipes = warp_pipes or {}

        # Celle già occupate da un tile multi-riga/colonna (es. tubi)
        pipe_covered: set = set()

        for row_idx, row in enumerate(tile_rows):
            col_idx = 0
            while col_idx < len(row):
                ch = row[col_idx]

                if ch == 'G':
                    variant = "ug" if "underground" in self._data.get("music","") or \
                              "castle" in self._data.get("music","") else "ow"
                    self._tiles.append(GroundTile(col_idx, row_idx, variant))

                elif ch == 'B':
                    contains = special_map.get((col_idx, row_idx))
                    b = BrickBlock(col_idx, row_idx, contains=contains)
                    b.register_bump_callback(self._on_brick_bump)
                    self._tiles.append(b)

                elif ch == '?':
                    contains = special_map.get((col_idx, row_idx), EntityType.COIN)
                    q = QuestionBlock(col_idx, row_idx, contains=contains)
                    q.register_release_callback(self._on_block_release)
                    self._tiles.append(q)

                elif ch == 'P':
                    # Salta celle già coperte da un tubo precedente
                    if (col_idx, row_idx) not in pipe_covered:
                        height = 1
                        r2 = row_idx + 1
                        while r2 < len(tile_rows) and col_idx < len(tile_rows[r2]) \
                              and tile_rows[r2][col_idx] == 'P':
                            pipe_covered.add((col_idx, r2))
                            height += 1
                            r2 += 1
                        pipe_covered.add((col_idx, row_idx))
                        warp = warp_pipes.get(col_idx)   # None se non è un tubo warp
                        self._tiles.append(
                            Pipe(col_idx, row_idx, height_tiles=height, warp_dest=warp)
                        )

                elif ch == 'F':
                    fp = FlagPole(col_idx, row_idx, ground_row=GROUND_ROW)
                    self._tiles.append(fp)
                    self._flagpole = fp

                elif ch == 'C':
                    self._tiles.append(CastleBrick(col_idx, row_idx))

                elif ch == 'A':
                    ax = AxeTile(col_idx, row_idx)
                    self._tiles.append(ax)
                    self._axe = ax   # riferimento per check in update()

                elif ch == 'N':
                    self._tiles.append(BridgeTile(col_idx, row_idx))

                col_idx += 1

    # Distanza davanti a Mario (px) entro cui si spawna un nemico
    _SPAWN_AHEAD_PX = 512

    def _spawn_one(self, e: dict):
        """Crea un'entità da un dict di definizione."""
        col   = e["col"]
        row   = e.get("row", GROUND_ROW - 1)
        etype = e["type"]
        x = col * TILE_SIZE
        y = row * TILE_SIZE

        if etype == EntityType.GOOMBA:
            self._enemies.append(Goomba(x, y))
        elif etype == EntityType.KOOPA_GREEN:
            self._enemies.append(KoopaTroopa(x, y, color="green"))
        elif etype == EntityType.KOOPA_RED:
            self._enemies.append(KoopaTroopa(x, y, color="red"))
        elif etype == EntityType.PIRANHA:
            pipe_y = e.get("pipe_y", row) * TILE_SIZE
            self._enemies.append(PiranhaPlant(x, y, pipe_top_y=pipe_y))
        elif etype == EntityType.SPINY:
            self._enemies.append(Spiny(x, y, e.get("direction", -1)))
        elif etype == EntityType.CHEEP_CHEEP:
            self._enemies.append(CheepCheep(x, y, color="red",
                                            direction=e.get("direction", -1)))
        elif etype == EntityType.CHEEP_CHEEP_GREEN:
            self._enemies.append(CheepCheep(x, y, color="green",
                                            direction=e.get("direction", -1)))
        elif etype == EntityType.BLOOPER:
            self._enemies.append(Blooper(x, y))
        elif etype == EntityType.PARATROOPA_GREEN:
            self._enemies.append(Paratroopa(x, y, color="green",
                                            direction=e.get("direction", -1)))
        elif etype == EntityType.PARATROOPA_RED:
            self._enemies.append(Paratroopa(x, y, color="red",
                                            direction=e.get("direction", -1)))
        elif etype == EntityType.BULLET_BILL:
            self._enemies.append(BulletBill(x, y, e.get("direction", -1)))
        elif etype == EntityType.BOWSER:
            self._enemies.append(Bowser(x, y, e.get("direction", -1)))
        elif etype == EntityType.COIN:
            self._items.append(Coin(x, y))
        elif etype == EntityType.MUSHROOM:
            self._items.append(Mushroom(x, y))
        elif etype == EntityType.MUSHROOM_1UP:
            self._items.append(Mushroom1UP(x, y))
        elif etype == EntityType.FIRE_FLOWER:
            self._items.append(FireFlower(x, y))
        elif etype == EntityType.STAR:
            self._items.append(Star(x, y))

    def _lazy_spawn(self, mario_x: float):
        """Spawna nemici/item dalla pool quando Mario si avvicina abbastanza."""
        if not self._spawn_pool:
            return
        threshold = mario_x + self._SPAWN_AHEAD_PX
        remaining = []
        for e in self._spawn_pool:
            ex = e["col"] * TILE_SIZE
            if ex <= threshold:
                self._spawn_one(e)
            else:
                remaining.append(e)
        self._spawn_pool = remaining

    def _on_block_release(self, block, mario):
        """Callback: un blocco ? ha rilasciato il suo contenuto."""
        contains = block.contains
        x = block.x
        y = block.y - TILE_SIZE

        if contains == EntityType.COIN:
            item = Coin(x + 3, y, from_block=True)
            item.collected = True   # già accreditata: evita doppio conteggio se Mario la tocca
            AudioManager().coin()
            mario.add_coin()
            self._float_texts.append(FloatingText(x, y - 8, "+200", (255, 255, 100)))
            self._items.append(item)
        else:
            # Qualsiasi powerup non-moneta: suona emerge
            AudioManager().powerup_emerge()
            if contains == EntityType.MUSHROOM:
                if mario.mario_state == MarioState.SMALL:
                    self._items.append(Mushroom(x, y))
                else:
                    self._items.append(FireFlower(x, y))
            elif contains == EntityType.MUSHROOM_1UP:
                self._items.append(Mushroom1UP(x, y))
            elif contains == EntityType.FIRE_FLOWER:
                self._items.append(FireFlower(x, block.y))  # emerge da dentro il blocco verso l'alto
            elif contains == EntityType.STAR:
                self._items.append(Star(x, y))

    def _on_brick_bump(self, block):
        """Callback: mattone colpito (mario piccolo) → spinge item sopra."""
        self._bump_items_above(block.x, block.y)

    def _bump_items_above(self, block_x: float, block_y: float):
        """Spinge verso l'alto gli item sopra il blocco colpito (bump mattone)."""
        bump_rect = pygame.Rect(int(block_x), int(block_y) - TILE_SIZE,
                                TILE_SIZE, TILE_SIZE)
        for item in self._items:
            if bump_rect.colliderect(item.body.aabb.as_rect()):
                item.body.vel[1] = -3.5   # piccolo salto verso l'alto
                item.body.on_ground = False

    # ------------------------------------------------------------------
    # Accessori
    # ------------------------------------------------------------------

    @property
    def timer_display(self) -> int:
        """Timer arrotondato per l'HUD."""
        return max(0, int(self._timer))

    @property
    def level_height_px(self) -> int:
        """Altezza del livello in pixel."""
        return self._level_h * TILE_SIZE

    def get_enemies(self) -> list:
        """Restituisce la lista dei nemici attivi."""
        return self._enemies

    def get_mario_start(self) -> tuple:
        """Restituisce la posizione iniziale di Mario in pixel (x, y)."""
        col, row = self._data.get("mario_start", (2, 11))
        return (col * TILE_SIZE, row * TILE_SIZE)

    # Solid rects per la fisica
    # ------------------------------------------------------------------

    def get_solid_rects(self) -> List[Tuple[pygame.Rect, int, object]]:
        """
        Restituisce la lista di (Rect, tile_type, block_ref) per la fisica.
        Include solo i tile solidi visibili + margine.
        """
        rects = []
        for tile in self._tiles:
            if not getattr(tile, "solid", True):
                continue
            if isinstance(tile, Pipe):
                for r in tile.get_rects():
                    rects.append((r, tile.tile_type, None))
            else:
                rects.append((tile.rect, tile.tile_type, tile))
        return rects

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------

    # Secondi fuori camera prima che un nemico venga rimosso
    _OFF_CAMERA_TIMEOUT = 8.0   # secondi
    # Limite Y oltre il quale il nemico è "caduto dalla mappa"
    _FALL_KILL_Y_MARGIN = 64    # pixel sotto al fondo del livello

    def check_warp(self, mario, input_handler) -> bool:
        """
        Controlla se Mario vuole entrare in un tubo warp (DOWN + su tubo).
        Se sì, imposta warp_triggered=True e warp_dest.
        Deve essere chiamato da GameManager ogni frame durante PLAYING.
        Restituisce True se il warp è stato attivato questo frame.
        """
        if self.warp_triggered:
            return False
        if not input_handler.moving_down():
            return False
        if not mario.body.on_ground:
            return False

        mario_rect = mario.rect
        for tile in self._tiles:
            if not isinstance(tile, Pipe):
                continue
            if tile.warp_dest is None:
                continue
            # Mario deve essere sopra la cima del tubo
            pipe_top_rect = pygame.Rect(tile.x, tile.y, TILE_SIZE * 2, 4)
            if mario_rect.colliderect(pipe_top_rect):
                self.warp_triggered = True
                self.warp_dest      = tile.warp_dest
                self._warp_timer    = 60   # frame animazione (Mario scende nel tubo)
                self._warp_mario    = mario
                self._warp_mario_y_start = mario.body.y
                dbg("LevelMgr", "warp triggered → %s" % str(tile.warp_dest))
                return True
        return False

    def update_warp_animation(self, dt: float) -> bool:
        """
        Aggiorna animazione warp (Mario scende nel tubo).
        Restituisce True quando l'animazione è completa e il warp può avvenire.
        """
        if not self.warp_triggered:
            return False
        self._warp_timer -= 1
        if self._warp_mario:
            self._warp_mario.body.pos[1] += 2.0   # scende lentamente nel tubo
            self._warp_mario.body.vel[0]  = 0.0
            self._warp_mario.body.update_aabb()
        return self._warp_timer <= 0

    def update(self, dt: float, mario, camera: Camera):
        """Aggiorna tutti gli oggetti del livello."""
        solid_rects = self.get_solid_rects()
        dt_sec = dt / 60.0   # 1 frame ≈ 1/60 s

        # Timer livello
        self._timer -= dt_sec
        if self._timer <= 0:
            self._timer  = 0
            self.time_up = True

        # Lazy spawn: spawna nemici vicini a Mario
        self._lazy_spawn(mario.body.x)

        # Aggiorna cannoni
        for cannon in self._cannons:
            cannon["timer"] -= 1
            if cannon["timer"] <= 0:
                cannon["timer"] = cannon["interval"]
                cx = cannon["x"]
                cy = cannon["y"] - TILE_SIZE // 2
                bb = BulletBill(cx, cy, cannon["direction"])
                self._enemies.append(bb)

        # Raccoglie le palle di fuoco pendenti di Bowser
        new_bowser_fb = []
        for enemy in self._enemies:
            if isinstance(enemy, Bowser):
                enemy.set_mario_x(mario.body.x)
                fbs = enemy.pending_fireballs
                new_bowser_fb.extend(fbs)
        self._enemies.extend(new_bowser_fb)

        # Aggiorna Blooper con posizione di Mario
        for enemy in self._enemies:
            if isinstance(enemy, Blooper):
                enemy.set_target_x(mario.body.x)

        # Check ascia (livello castello Bowser)
        axe = getattr(self, "_axe", None)
        if axe and not self.completed and mario.alive and not mario.is_dead:
            if axe.check_mario(mario):
                dbg("LevelMgr", "axe touched → level complete (castle)")
                # Rimuovi ponte: segna tutti i BridgeTile come non solidi
                for tile in self._tiles:
                    if isinstance(tile, BridgeTile):
                        tile.solid = False
                # Uccidi Bowser se presente
                for enemy in self._enemies:
                    if enemy.__class__.__name__ == "Bowser":
                        enemy.to_remove = True
                        enemy.alive = False
                self.completed = True

        # Check flagpole
        if self._flagpole and not self.completed:
            if self._flagpole.completed and not getattr(self, "_flagpole_logged", False):
                self._flagpole_logged = True
                dbg("LevelMgr", "flagpole completed world=%d-%d" % (self.world, self.level))
            pts, give_1up = self._flagpole.check_mario(mario)
            if pts:
                # NON suonare sfx_goal_flag: usa lo stesso file di theme_win.
                # Suonarli insieme causerebbe l'audio doppio. theme_win parte in
                # _on_level_complete (quando flagpole.completed = True).
                dbg("LevelMgr", "flagpole tocco mario pts=%d give_1up=%s" % (pts, give_1up))
                mario.add_score(pts)
                self._float_texts.append(
                    FloatingText(self._flagpole.x, self._flagpole._pole_top_y,
                                 f"+{pts}", (255, 220, 0)))
                if give_1up:
                    mario.lives += 1
                    AudioManager().one_up()
                    self._float_texts.append(
                        FloatingText(self._flagpole.x, self._flagpole._pole_top_y - 16,
                                     "1UP!", (80, 255, 80)))
            if self._flagpole.completed:
                dbg("LevelMgr", "flagpole.completed → level completed")
                self.completed = True

        # Aggiorna tile interattivi
        for tile in self._tiles:
            if hasattr(tile, "update"):
                tile.update()

        level_bottom = self._level_h * TILE_SIZE + self._FALL_KILL_Y_MARGIN

        # Aggiorna nemici
        for enemy in self._enemies:
            # --- pulizia: caduto dalla mappa ---
            if enemy.y > level_bottom:
                enemy.to_remove = True
                continue

            visible = camera.is_visible(enemy.x, enemy.y, 32, 32, margin=64)

            if not visible:
                # Accumula il tempo fuori camera
                enemy._off_camera_time = getattr(enemy, "_off_camera_time", 0.0) + dt_sec
                if enemy._off_camera_time > self._OFF_CAMERA_TIMEOUT:
                    enemy.to_remove = True
                enemy.active = False
                # Aggiorna comunque physics/animazione se già morto (squish)
                if not enemy.alive:
                    enemy.update(dt, solid_rects)
                continue

            enemy._off_camera_time = 0.0
            enemy.active = True
            enemy.update(dt, solid_rects)

            # Collisione Mario-Nemico
            if mario.alive and not mario.is_dead:
                self._check_mario_enemy(mario, enemy)

        # Guscio in moto: controlla collisione con altri nemici
        for shell_enemy in self._enemies:
            if not isinstance(shell_enemy, KoopaTroopa):
                continue
            if not (shell_enemy.in_shell and shell_enemy.shell_moving):
                continue
            shell_rect = shell_enemy.body.aabb.as_rect()
            for victim in self._enemies:
                if victim is shell_enemy or not victim.alive:
                    continue
                if shell_rect.colliderect(victim.body.aabb.as_rect()):
                    if hasattr(victim, "hit_by_fireball"):
                        victim.hit_by_fireball()
                    pts, give_1up = mario.combo_hit()
                    col   = (80, 255, 80) if give_1up else (255, 200, 50)
                    label = "1UP!" if give_1up else f"+{pts}"
                    self._float_texts.append(
                        FloatingText(victim.x, victim.y - 8, label, col))
                    self._effects.append(PoofEffect(victim.x, victim.y))
                    if give_1up:
                        AudioManager().one_up()
                    else:
                        AudioManager().stomp()

        # Collisione nemico-nemico: inversione di direzione al contatto
        active_enemies = [e for e in self._enemies if e.alive and not getattr(e, "to_remove", False)]
        for i, ea in enumerate(active_enemies):
            for eb in active_enemies[i + 1:]:
                # Salta gusci in moto (già gestiti sopra)
                if isinstance(ea, KoopaTroopa) and ea.in_shell and ea.shell_moving:
                    continue
                if isinstance(eb, KoopaTroopa) and eb.in_shell and eb.shell_moving:
                    continue
                if ea.body.aabb.as_rect().colliderect(eb.body.aabb.as_rect()):
                    # Inverti entrambi
                    for e in (ea, eb):
                        if hasattr(e, "direction"):
                            e.direction *= -1
                            e.body.vel[0] = abs(e.body.vel[0]) * e.direction
                            e.facing_right = e.direction > 0
                    # Separa leggermente per evitare loop di collisione
                    overlap = 2
                    ea.body.pos[0] -= overlap
                    eb.body.pos[0] += overlap
                    ea.body.update_aabb()
                    eb.body.update_aabb()

        # Rimuovi nemici marcati
        self._enemies = [e for e in self._enemies if not getattr(e, "to_remove", False)]

        # Aggiorna item
        for item in self._items:
            item.update(dt, solid_rects)
            if mario.alive and not mario.is_dead:
                if mario.rect.colliderect(item.body.aabb.as_rect()):
                    if hasattr(item, "collect"):
                        item.collect(mario)
                        # FloatingText +100 per monete in aria (non da blocco)
                        if isinstance(item, Coin) and not getattr(item, "_bouncing", False):
                            self._float_texts.append(
                                FloatingText(item.body.x, item.body.y - 8,
                                             "+100", (255, 240, 80)))
        self._items = [it for it in self._items if not getattr(it, "to_remove", False)]

        # Aggiorna testi galleggianti
        for ft in self._float_texts:
            ft.update()
        self._float_texts = [ft for ft in self._float_texts if not ft.to_remove]

        # Aggiorna effetti (StarBurst, ecc.)
        for ef in self._effects:
            ef.update()
        self._effects = [ef for ef in self._effects if not ef.to_remove]

    # ------------------------------------------------------------------
    # Collisione Mario - Nemico
    # ------------------------------------------------------------------

    @staticmethod
    def _is_stomp(mario, mario_rect, enemy_rect) -> bool:
        """
        True se Mario sta stompando il nemico dall'alto.
        Valido per qualsiasi nemico: Goomba, KoopaTroopa, Paratroopa.
        """
        stomp_thresh = max(12, int(mario.body.vel[1]) + 8)
        return (mario.body.vel[1] >= 0.0                       # in discesa (o piatto)
                and mario_rect.centery <= enemy_rect.centery   # Mario sopra il centro
                and mario_rect.bottom - enemy_rect.top <= stomp_thresh)

    def _check_mario_enemy(self, mario, enemy):
        """Gestisce la collisione tra Mario e un nemico."""
        if not enemy.alive and not getattr(enemy, "shell_moving", False):
            return

        mario_rect = mario.rect
        enemy_rect = enemy.body.aabb.as_rect()
        if not mario_rect.colliderect(enemy_rect):
            return

        # PiranhaPlant: danno solo quando è visibile e fuori dal tubo
        if isinstance(enemy, PiranhaPlant):
            if getattr(enemy, "can_damage", False):
                mario.take_damage()
            return

        # BowserFireball: danno diretto a contatto (non stompabile)
        if isinstance(enemy, BowserFireball):
            mario.take_damage()
            enemy.to_remove = True
            return

        # Paratroopa: stomp → diventa KoopaTroopa
        if isinstance(enemy, Paratroopa):
            if not enemy.alive:
                return
            if self._is_stomp(mario, mario_rect, enemy_rect):
                pts, give_1up = mario.combo_hit()
                enemy.stomp()
                mario.body.vel[1] = -5.0
                mario.body.on_ground = False
                # Spawna Koopa al posto del Paratroopa
                koopa = KoopaTroopa(enemy.x, enemy.y, color="green"
                                    if enemy.color == "green" else "red")
                self._enemies.append(koopa)
                self._float_texts.append(FloatingText(enemy.x, enemy.y - 8,
                    f"+{pts}", (255, 255, 100)))
                AudioManager().stomp()
                return
            else:
                mario.take_damage()
                return

        # ── Star power: uccide qualsiasi nemico ───────────────────────
        if mario._star_active:
            if hasattr(enemy, "hit_by_fireball"):
                enemy.hit_by_fireball()
            pts, give_1up = mario.combo_hit()
            col = (80, 255, 80) if give_1up else (255, 200, 50)
            self._float_texts.append(FloatingText(enemy.x, enemy.y - 8,
                "1UP!" if give_1up else f"+{pts}", col))
            self._effects.append(PoofEffect(enemy.x, enemy.y))
            return

        # ── Nemici che danneggiano Mario in ogni caso ──────────────────
        # Spiny, Bowser, BulletBill, CheepCheep, Blooper: solo fuoco/stella
        if isinstance(enemy, (Spiny, Bowser, BulletBill, CheepCheep, Blooper)):
            mario.take_damage()
            return

        # ── KoopaTroopa ────────────────────────────────────────────────
        if isinstance(enemy, KoopaTroopa):
            is_real_stomp = self._is_stomp(mario, mario_rect, enemy_rect)

            if is_real_stomp:
                if enemy.in_shell and enemy.shell_moving:
                    # Stomp su guscio rotolante → si ferma + score
                    pts, give_1up = mario.combo_hit()
                    enemy.stomp()
                    mario.body.vel[1] = -5.0
                    mario.body.on_ground = False
                    col = (80, 255, 80) if give_1up else (255, 255, 100)
                    self._float_texts.append(FloatingText(
                        enemy.x, enemy.y - 8, "1UP!" if give_1up else f"+{pts}", col))
                    AudioManager().stomp()
                elif enemy.in_shell:
                    # Stomp su guscio fermo → koopa ucciso
                    enemy.stomp()
                    mario.body.vel[1] = -5.0
                    mario.body.on_ground = False
                    AudioManager().stomp()
                else:
                    # Stomp su Koopa in piedi → entra nel guscio
                    enemy.stomp()
                    pts, give_1up = mario.combo_hit()
                    mario.body.vel[1] = -5.0
                    mario.body.on_ground = False
                    mario._invincible_timer = max(mario._invincible_timer, 6)
                    col = (80, 255, 80) if give_1up else (255, 255, 100)
                    self._float_texts.append(FloatingText(
                        enemy.x, enemy.y - 8, "1UP!" if give_1up else f"+{pts}", col))
                    AudioManager().stomp()
            else:
                # Contatto laterale / dal basso
                if enemy.in_shell and not enemy.shell_moving:
                    # Spinta laterale → guscio rotola nella direzione opposta a Mario
                    direction = 1 if mario.body.x < enemy.body.x else -1
                    enemy.kick(direction)
                elif enemy.in_shell and enemy.shell_moving:
                    # Guscio in moto colpisce Mario → danno
                    mario.take_damage()
                else:
                    mario.take_damage()
            return

        # ── Goomba: UNICO nemico uccidibile con lo stomp ───────────────
        if isinstance(enemy, Goomba):
            if self._is_stomp(mario, mario_rect, enemy_rect):
                enemy.stomp()
                pts, give_1up = mario.combo_hit()
                mario.body.vel[1] = -5.0
                mario.body.on_ground = False
                mario._invincible_timer = max(mario._invincible_timer, 6)
                col = (80, 255, 80) if give_1up else (255, 255, 100)
                self._float_texts.append(FloatingText(
                    enemy.x, enemy.y - 8, "1UP!" if give_1up else f"+{pts}", col))
                if give_1up:
                    AudioManager().one_up()
                else:
                    AudioManager().stomp()
                self._effects.append(PoofEffect(enemy.x, enemy.y))
            else:
                mario.take_damage()
            return

        # ── Tutti gli altri: solo danno a Mario ────────────────────────
        mario.take_damage()


    # ------------------------------------------------------------------
    # Draw
    # ------------------------------------------------------------------

    def draw(self, surface, camera):
        """Renderizza sfondo, tiles, nemici, item e testi galleggianti."""
        surface.fill(self._sky_color)

        if self._background:
            surface.blit(self._background, (0, 0))

        # Decorazioni di sfondo (castello, ecc.) — prima dei tile
        for dec in self._decorations:
            dec.draw(surface, camera)

        for tile in self._tiles:
            if camera.is_visible(tile.x, tile.y, TILE_SIZE, TILE_SIZE, margin=16):
                tile.draw(surface, camera)

        for item in self._items:
            if camera.is_visible(item.x, item.y, TILE_SIZE, TILE_SIZE, margin=16):
                item.draw(surface, camera)

        for enemy in self._enemies:
            if camera.is_visible(enemy.x, enemy.y, 32, 32, margin=16):
                enemy.draw(surface, camera)

        for ft in self._float_texts:
            ft.draw(surface, camera)
        for ef in self._effects:
            ef.draw(surface, camera)
