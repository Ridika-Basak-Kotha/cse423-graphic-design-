from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18
import math, random, time
Wi_w, Wi_h = 1000, 800
Aspect = Wi_w / Wi_h
g_len = 600
floor_tiles = 60
camera_angle = 45.0
camera_r = 900
camera_h = 550.0
third_p = True
fovy = 120
play_x, play_y = 0.0, 0.0
play_angle = 0.0
play_speed = 8.0
play_turn = 5.0
play_r = 30.0
play_alive = True
lives = 5
score = 0
bull_missed = 0
maximum_miss = 10
bull_sp = 20.0
bull_sz = 8.0
bull_max_dis = 2000
bull_countdown = 0.12
last_shot_t = 0.0
bull = []
num_of_enimies = 5
enemy_r_base = 26.0
enemy_pulse_amp = 9.0
enemy_sp = 2.4
enemy = []
cheat_mode = False
cheat_follow = False
auto_sp = 2.0
rand_seed = 423
random.seed(rand_seed)
prev_t = None
sphere_quad = gluNewQuadric()
cylinder_quad = gluNewQuadric()
def clamp(v, lo, hi):
    return max(lo, min(hi, v))
def world_bounds():
    m = 40.0
    return (-g_len + m, g_len - m, -g_len + m, g_len - m)
def reset_game():
    global play_x, play_y, play_angle, lives, score, bull_missed, bull, enemy, play_alive, cheat_mode, cheat_follow, last_shot_t
    play_x, play_y = 0.0, 0.0
    play_angle = 0.0
    lives = 5
    score = 0
    bull_missed = 0
    play_alive = True
    bull = []
    enemy = []
    spawn_enemies()
    cheat_mode = False
    cheat_follow = False
    last_shot_t = 0.0
def spawn_enemies():
    global enemy
    enemy = []
    xmin, xmax, ymin, ymax = world_bounds()
    for _ in range(num_of_enimies):
        while True:
            ex = random.uniform(xmin, xmax)
            ey = random.uniform(ymin, ymax)
            if math.hypot(ex - play_x, ey - play_y) > 200.0:
                enemy.append({"X": ex, "Y": ey})
                break
def respawn_en(i):
    xmin, xmax, ymin, ymax = world_bounds()
    while True:
        ex = random.uniform(xmin, xmax)
        ey = random.uniform(ymin, ymax)
        if math.hypot(ex - play_x, ey - play_y) > 200.0:
            enemy[i]["X"] = ex
            enemy[i]["Y"] = ey
            break
def drawing_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, Wi_w, 0, Wi_h)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
def get_camera():
    if third_p or not play_alive:
        ang = math.radians(camera_angle)
        cx = camera_r * math.cos(ang)
        cy = camera_r * math.sin(ang)
        cz = camera_h
        return cx, cy, cz
    else:
        off_back = 60.0
        off_up = 40.0
        ang = math.radians(play_angle)
        cx = play_x - off_back * math.cos(ang)
        cy = play_y - off_back * math.sin(ang)
        cz = off_up
        if cheat_mode and cheat_follow:
            k = nearest_enemy_index()
            if k is not None:
                ex = enemy[k]["X"] - play_x
                ey = enemy[k]["Y"] - play_y
                tar_ang = math.degrees(math.atan2(ey, ex))
                delta = (tar_ang - play_angle + 540) % 360 - 100
                cx -= 0.4 * delta
                cy += 0.4 * delta
        return cx, cy, cz
def setup_cam():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovy, Aspect, 0.1, 2000.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    cx, cy, cz = get_camera()
    gluLookAt(cx, cy, cz, 0, 0, 0, 0, 0, 1)
def draw_floor():
    tiles = int((2 * g_len) // floor_tiles)
    start = -g_len
    glBegin(GL_QUADS)
    for i in range(tiles):
        for j in range(tiles):
            x0 = start + i * floor_tiles
            y0 = start + j * floor_tiles
            x1 = x0 + floor_tiles
            y1 = y0 + floor_tiles
            if (i + j) % 2 == 0:
                glColor3f(0.12, 0.12, 0.14)
            else:
                glColor3f(0.18, 0.18, 0.22)
            glVertex3f(x0, y0, 0)
            glVertex3f(x1, y0, 0)
            glVertex3f(x1, y1, 0)
            glVertex3f(x0, y1, 0)
    glEnd()
def cube_draw(size):
    glutSolidCube(size)
def sphere_draw(r):
    gluSphere(sphere_quad, r, 20, 20)
def cylinder_draw(r0, r1, h):
    gluCylinder(cylinder_quad, r0, r1, h, 20, 10)
def player_draw():
    glPushMatrix()
    glTranslatef(play_x, play_y, 0.0)
    glColor3f(0.9, 0.7, 0.2)
    sphere_draw(28.0)
    glPushMatrix()
    glTranslatef(0, 0, 45.0)
    glColor3f(0.95, 0.85, 0.65)
    sphere_draw(16.0)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 0, 20.0)
    glColor3f(0.2, 0.6, 0.9)
    cube_draw(30.0)
    glPopMatrix()
    glRotatef(play_angle, 0, 0, 1)
    glPushMatrix()
    glTranslatef(18.0, 0.0, 24.0)
    glColor3f(0.3, 0.3, 0.35)
    cube_draw(14.0)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(25.0, 0.0, 24.0)
    glRotatef(90, 0, 1, 0)
    glColor3f(0.8, 0.8, 0.85)
    cylinder_draw(4.5, 4.5, 35.0)
    glPopMatrix()
    glPopMatrix()
def enemy_draw(ex, ey, t_now):
    r = enemy_r_base + enemy_pulse_amp * math.sin(t_now * 2.0 + (ex + ey) * 0.01)
    glPushMatrix()
    glTranslatef(ex, ey, 0.0)
    glColor3f(0.9, 0.2, 0.25)
    sphere_draw(r)
    glTranslatef(0.0, 0.0, r * 0.65)
    glColor3f(0.95, 0.35, 0.4)
    sphere_draw(r * 0.55)
    glPopMatrix()
def draw_bull(b):
    glPushMatrix()
    glTranslatef(b["X"], b["Y"], 16.0)
    glColor3f(1.0, 1.0, 0.2)
    cube_draw(bull_sz)
    glPopMatrix()
def move_enemies(dt):
    global lives, play_alive
    if not play_alive: return
    for i, e in enumerate(enemy):
        vx = play_x - e["X"]
        vy = play_y - e["Y"]
        d = math.hypot(vx, vy) + 1e-6
        step = enemy_sp * dt * 60.0
        e["X"] += step * (vx / d)
        e["Y"] += step * (vy / d)
        if math.hypot(e["X"] - play_x, e["Y"] - play_y) < play_r + 20.0:
            lives -= 1
            respawn_en(i)
            if lives <= 0:
                player_die()
def nearest_enemy_index():
    best = None
    best_d = 1e9
    for i, e in enumerate(enemy):
        d = math.hypot(e["X"] - play_x, e["Y"] - play_y)
        if d < best_d:
            best_d = d
            best = i
    return best
def player_die():
    global play_alive, cheat_mode
    play_alive = False
    cheat_mode = False
def try_fire():
    global last_shot_t, bull
    if not play_alive: return
    t = time.time()
    if t - last_shot_t < bull_countdown: return
    last_shot_t = t
    ang = math.radians(play_angle)
    bx = play_x + 30.0 * math.cos(ang)
    by = play_y + 30.0 * math.sin(ang)
    bull.append({"X": bx, "Y": by, "angle": play_angle, "traveled": 0.0})
def up_bull(dt):
    global bull, score, bull_missed
    x_min, x_max, y_min, y_max = world_bounds()
    new = []
    for b in bull:
        ang = math.radians(b["angle"])
        step = bull_sp * dt * 60.0
        b["X"] += step * math.cos(ang)
        b["Y"] += step * math.sin(ang)
        b["traveled"] += step
        out = (b["X"] < x_min or b["X"] > x_max or b["Y"] < y_min or b["Y"] > y_max)
        too_far = b["traveled"] > bull_max_dis
        hit = False
        if not out and not too_far:
            for i, e in enumerate(enemy):
                if math.hypot(b["X"] - e["X"], b["Y"] - e["Y"]) < (enemy_r_base + 10.0):
                    score += 1
                    respawn_en(i)
                    hit = True
                    break
        if hit: continue
        if out or too_far:
            bull_missed += 1
            continue
        new.append(b)
    bull = new
def cheat_proces(dt):
    global play_angle
    if not cheat_mode or not play_alive: return
    play_angle = (play_angle + auto_sp) % 360.0
    m = nearest_enemy_index()
    if m is None: return
    ex = enemy[m]["X"] - play_x
    ey = enemy[m]["Y"] - play_y
    target_ang = math.degrees(math.atan2(ey, ex)) % 360.0
    delta = (target_ang - play_angle + 540) % 360 - 180
    if abs(delta) < 10.0 and math.hypot(ex, ey) < 800.0:
        try_fire()
def key_listener(key, x, y):
    global play_x, play_y, play_angle, third_p, cheat_mode, cheat_follow
    if key == b'w' and play_alive:
        ang = math.radians(play_angle)
        nx = play_x + play_speed * math.cos(ang)
        ny = play_y + play_speed * math.sin(ang)
        xmin, xmax, ymin, ymax = world_bounds()
        play_x = clamp(nx, xmin, xmax)
        play_y = clamp(ny, ymin, ymax)
    if key == b's' and play_alive:
        ang = math.radians(play_angle)
        nx = play_x - play_speed * math.cos(ang)
        ny = play_y - play_speed * math.sin(ang)
        xmin, xmax, ymin, ymax = world_bounds()
        play_x = clamp(nx, xmin, xmax)
        play_y = clamp(ny, ymin, ymax)
    if key == b'a' and play_alive: play_angle = (play_angle + play_turn) % 360.0
    if key == b'd' and play_alive: play_angle = (play_angle - play_turn) % 360.0
    if key == b'c': cheat_mode = not cheat_mode
    if key == b'v': cheat_follow = not cheat_follow
    if key == b'r': reset_game()
def mouseLis(button, state, x, y):
    global third_p
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN: try_fire()
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN: third_p = not third_p
def specialKeyLis(key, x, y):
    global camera_angle, camera_h
    if key == GLUT_KEY_LEFT: camera_angle = (camera_angle + 2.5) % 360.0
    if key == GLUT_KEY_RIGHT: camera_angle = (camera_angle - 2.5) % 360.0
    if key == GLUT_KEY_UP: camera_h = clamp(camera_h + 15.0, 120.0, 1200.0)
    if key == GLUT_KEY_DOWN: camera_h = clamp(camera_h - 15.0, 120.0, 1200.0)
def draw_player_dead_pose():
    glPushMatrix()
    glTranslatef(play_x, play_y, 0.0)
    glRotatef(90, 0, 1, 0)
    glColor3f(0.9, 0.7, 0.2)
    sphere_draw(28.0)
    glPushMatrix()
    glTranslatef(0, 0, 45.0)
    glColor3f(0.95, 0.85, 0.65)
    sphere_draw(16.0)
    glPopMatrix()
    glPopMatrix()
def Screenshow():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, Wi_w, Wi_h)
    setup_cam()
    draw_floor()
    for b in bull: draw_bull(b)
    t_now = time.time()
    for e in enemy: enemy_draw(e["X"], e["Y"], t_now)
    if play_alive: player_draw()
    else: draw_player_dead_pose()
    drawing_text(12, Wi_h - 30, f"Life: {lives}   Score: {score}   Missed: {bull_missed}/{maximum_miss}")
    mode = "3rd-Person" if third_p else "1st-Person"
    cheat = "ON" if cheat_mode else "OFF"
    cfollow = "ON" if (cheat_follow and not third_p and cheat_mode) else "OFF"
    drawing_text(12, Wi_h - 58, f"Camera: {mode}   Cheat: {cheat}   Cheat-Follow(FP only): {cfollow}")
    if not play_alive: drawing_text(Wi_w * 0.35, Wi_h * 0.5, "GAME OVER - Press R to Restart")
    glutSwapBuffers()
def idle():
    global prev_t, bull_missed
    t = time.time()
    if prev_t is None: 
       prev_t = t
    dt = min(t - prev_t, 0.05)
    prev_t = t
    move_enemies(dt)
    up_bull(dt)
    cheat_proces(dt)
    if bull_missed >= maximum_miss and play_alive: player_die()
    glutPostRedisplay()
def init_gl_state():
    glClearColor(0.05, 0.06, 0.08, 1.0)
    glEnable(GL_DEPTH_TEST)
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(Wi_w, Wi_h)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy - CSE423 3D Lab")
    init_gl_state()
    reset_game()
    glutDisplayFunc(Screenshow)
    glutKeyboardFunc(key_listener)
    glutSpecialFunc(specialKeyLis)
    glutMouseFunc(mouseLis)
    glutIdleFunc(idle)
    glutMainLoop()
if __name__ == "__main__":
    main()
