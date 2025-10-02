from OpenGL.GL import*
from OpenGL.GLUT import*
from OpenGL.GLU import*
import random
import time
w_Width,w_Height=800,600
back_color=[0.0,0.0,0.0]
color_changing_speed=0.01
speed=2.0
rain_speed=2.0
rain_direction=0.0
rain_drops=200
raindrops=[]
animate_time=0.0
def initialize_raindrops():
    global raindrops
    raindrops=[]
    for _ in range(rain_drops):
        x=random.randint(0,w_Width)
        y=random.randint(0,w_Height)
        raindrops.append([x,y])
def set_ortho_projection():
    glViewport(0,0,w_Width,w_Height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0.0,w_Width,0.0,w_Height)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
def draw_house():
   glColor3f(0.0,1.0,1.0)
   glBegin(GL_LINES)
   glVertex2f(166,166)
   glVertex2f(333,166)
   glVertex2f(166,166)
   glVertex2f(166,333)
   glVertex2f(333,166)
   glVertex2f(333,333)
   glVertex2f(166,333)
   glVertex2f(333,333)
   glEnd()
   glColor3f(1.0,0.0,1.0)
   glBegin(GL_LINES)
   glVertex2f(233,166)
   glVertex2f(233,250)
   glVertex2f(233,250)
   glVertex2f(270,250)
   glVertex2f(270,255)
   glVertex2f(270,266)
   glEnd()
   glColor3f(1.0,1.0,0.0)
   glBegin(GL_TRIANGLES)
   glVertex2f(266,333)
   glVertex2f(333,333)
   glVertex2f(255,455)
   glEnd()
def draw_raining():
    bg_brightness=(back_color[0]+back_color[1]+back_color[2])/3
    rain_color_intensity=0.4+(1.0-bg_brightness)*0.4
    glColor3f(rain_color_intensity*0.8,rain_color_intensity*0.9,rain_color_intensity*1.0)
    glBegin(GL_LINES)
    for x,y in raindrops:
        glVertex2f(x,y)
        glVertex2f(x+rain_direction*15,y-15)
    glEnd()
def rain_position_updating():

    global raindrops,animate_time,w_Width,w_Height
    current_time=time.time()
    delta_time=current_time-animate_time
    animate_time=current_time
    effective_speed=speed*delta_time*100.0
    for i in range(len(raindrops)):
        x ,y=raindrops[i]
        y-=effective_speed
        x+=rain_direction*effective_speed*0.5
        if y<0:
            x=random.randint(0,w_Width)
            y=w_Height
        if x<0:
            x=w_Width
        elif x>w_Width:
            x=0
        raindrops[i]=[x,y]
def show_screen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    set_ortho_projection()
    glClearColor(back_color[0],back_color[1],back_color[2],1.0)
    draw_house()
    draw_raining()
    glutSwapBuffers()

def idle_func():
    rain_position_updating()
    glutPostRedisplay()
    time.sleep(0.01)
def handle_keypress(key,x,y):
    global back_color
    if key==b'l':
        for i in range(len(back_color)):
            back_color[i]=min(1.0,back_color[i]+color_changing_speed)
    elif key== b'd':
        for i in range(len(back_color)):
            back_color[i]=max(0.0,back_color[i]-color_changing_speed)
    glutPostRedisplay()
def handle_special_keys(key,x,y):
    global rain_direction
    if key == GLUT_KEY_LEFT:
        rain_direction-=0.1
    elif key==GLUT_KEY_RIGHT:
        rain_direction+=0.1
    rain_direction=max(-2.0,min(2.0,rain_direction))
    glutPostRedisplay()               
def main():
    global animate_time
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA)
    glutInitWindowSize(w_Width,w_Height)
    glutInitWindowPosition(60,60)
    glutCreateWindow(b"House with Rain and Day/Night Cycle")
    initialize_raindrops()
    glutDisplayFunc(show_screen)
    glutIdleFunc(idle_func)
    glutKeyboardFunc(handle_keypress)
    glutSpecialFunc(handle_special_keys)
    animate_time=time.time()
    glutMainLoop()
if __name__=="__main__":
    main()

    
#the amazing box
from OpenGL.GL import*
from OpenGL.GLUT import*
from OpenGL.GLU import*
import random
import time
import sys
BOX_WIDTH,BOX_HEIGHT=800,600
BOX_LEFT,BOX_BOTTOM=100,100
BOX_RIGHT,BOX_TOP=BOX_LEFT+600,BOX_BOTTOM+400
moving_points=[]
point_base_speed=50.0
Blinking=False
start_time=0.0
blink_cycle_duration=1.0
is_frozen =False
last_frame_time=0.0
def ortho_projection():
    glViewport(0,0,BOX_WIDTH,BOX_HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0.0,BOX_WIDTH,0.0,BOX_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def draw_boundary():
    glColor3f(0.8,0.8,0.8)
    glLineWidth(2.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(BOX_LEFT,BOX_BOTTOM)
    glVertex2f(BOX_RIGHT,BOX_BOTTOM)
    glVertex2f(BOX_RIGHT,BOX_TOP)
    glVertex2f(BOX_LEFT,BOX_TOP)
    glEnd()

def draw_moving_points():
    glPointSize(8.0)
    glBegin(GL_POINTS)
    for point in moving_points:
        glColor3f(point[8],point[9],point[10])
        glVertex2f(point[0],point[1])
    glEnd()
def update():
    global moving_points,last_frame_time,Blinking,start_time,is_frozen
    current_time=time.time()
    delta_time=current_time-last_frame_time
    last_frame_time=current_time
    if is_frozen:
        return
    for i in range(len(moving_points)):
        point=moving_points
        x, y, dx, dy, r_orig, g_orig, b_orig, speed, current_r, current_g, current_b = point
        x+=dx*speed*delta_time
        y+=dy*speed*delta_time
        if x<BOX_LEFT:
            x=BOX_LEFT
            dx=-dx
        elif x>BOX_RIGHT:
            x=BOX_RIGHT
            dx=-dx
        if y<BOX_BOTTOM:
            y=BOX_BOTTOM
            dy=-dy
        elif y>BOX_TOP:
            Y=BOX_TOP
            dy=-dy
        if Blinking:
            elapsed_blink_time = (current_time - start_time) % blink_cycle_duration
            if elapsed_blink_time < blink_cycle_duration / 2.0:
                fade_factor = 1.0 - (elapsed_blink_time / (blink_cycle_duration / 2.0))
                current_r = r_orig * fade_factor
                current_g = g_orig * fade_factor
                current_b = b_orig * fade_factor
            else:
                fade_factor = (elapsed_blink_time - (blink_cycle_duration / 2.0)) / (blink_cycle_duration / 2.0)
                current_r = r_orig * fade_factor
                current_g = g_orig * fade_factor
                current_b = b_orig * fade_factor
        else:
            current_r, current_g, current_b = r_orig, g_orig, b_orig
        moving_points[i] = [x, y, dx, dy, r_orig, g_orig, b_orig, speed, current_r, current_g, current_b] 
def show_screen():
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    ortho_projection()
    glClearColor(0.0,0.0,0.0,1.0) 
    draw_boundary()
    draw_moving_points()
    glutSwapBuffers()

def idle_func():
    update()
    glutPostRedisplay()
def mouseclick(button, state, x, y):
    global moving_points, Blinking, blink_start_time, is_frozen
    if is_frozen:
      return 
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        if BOX_LEFT <= x <= BOX_RIGHT and BOX_BOTTOM <= y <= BOX_TOP:
            dx = random.choice([-1, 1])
            dy = random.choice([-1, 1])
            r= random.random()
            g= random.random()
            b = random.random()
            moving_points.append([x, y, dx, dy, r, g, b, point_base_speed, r, g, b])
            glutPostRedisplay()
    elif button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        Blinking = not Blinking 
        if Blinking:
            start_time = time.time()
        else:
            for i in range(len(moving_points)):
                point = moving_points[i]
                point[8], point[9], point[10] = point[4], point[5], point[6]
        glutPostRedisplay()
def keyboard_keys(key, x, y):
    global is_frozen
    if key == b' ': 
        is_frozen = not is_frozen 
        glutPostRedisplay()
    elif key == b'\x1b':  
        print("Exiting program.")
        sys.exit(0)
def special_keys(key,x,y):
    global point_base_speed,is_frozen
    if is_frozen:
        return
    if key==GLUT_KEY_UP:
        point_base_speed = min(200.0, point_base_speed + 10.0)
    elif key == GLUT_KEY_DOWN:
        point_base_speed = max(10.0, point_base_speed - 10.0) 
    for i in range(len(moving_points)):
        moving_points[i][7] = point_base_speed
    glutPostRedisplay()
def run():
    global last_frame_time_task2
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA)
    glutInitWindowSize(BOX_WIDTH, BOX_HEIGHT)
    glutInitWindowPosition(50, 50)
    glutCreateWindow(b"Task 2: The Amazing Box")
    ortho_projection()
    glutDisplayFunc(show_screen)
    glutIdleFunc(idle_func)
    glutMouseFunc(mouseclick)
    glutKeyboardFunc(keyboard_keys) 
    glutSpecialFunc(special_keys) 
    last_frame_time_task2 = time.time()
    glutMainLoop()
if __name__ == "__main__":
    run()