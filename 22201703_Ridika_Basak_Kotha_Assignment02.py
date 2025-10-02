from OpenGL.GL import*
from OpenGL.GLUT import*
from OpenGL.GLU import*
import sys
import time
import random
w,h=1000,800
diamond_s=h-100
diamond_x=random.randint(100,w-100)
speed=100
acc=8
catch_x=w//2-40
catch_s=30
l_time=time.time()
score=0
g_over=False
pauss=False
diamond_c=[1.0,1.0,1.0]
but_w=100
but_h=30
t_w=but_w*3+20*2
s_x=(w-t_w)//2
top=h-40
def f_zone(x1,y1,x2,y2):
    x_prime=x2-x1
    y_prime=y2-y1
    abs_dx=abs(x_prime)
    abs_dy=abs(y_prime)
    if abs_dx>=abs_dy:
        if x_prime>=0 and y_prime>=0:
            return 0
        if x_prime>=0 and y_prime<0:
            return 7
        if x_prime<0 and y_prime>=0:
            return 3
        if x_prime<0 and y_prime<0:
            return 4
    else:
        if x_prime>=0 and y_prime>=0:
            return 1
        if x_prime>=0 and y_prime<0:
            return 6
        if x_prime<0 and y_prime>=0:
            return 2
        if x_prime<0 and y_prime<0:
            return 5
def convert_z0(x,y,zone):
    if zone==0:
        return x,y
    elif zone ==1:
        return y,x
    elif zone==2:
        return y,-x
    elif zone==3:
        return -x,y
    elif zone==4:
        return -x,-y
    elif zone ==5:
        return -y,-x
    elif zone==6:
        return -y,x
    elif zone==7:
        return x,-y
    
def back_original(x,y,zone):
    if zone==0 :
        return x,y
    elif zone==1:
        return y,x
    elif zone==2:
        return -y,x
    elif zone==3:
        return -x,y
    elif zone==4:
        return -x,-y
    elif zone==5:
        return -y,-x
    elif zone ==6:
        return y,-x
    elif zone==7:
        return x,-y
def pixel(x,y):
    glBegin(GL_POINTS)
    glVertex2i(x,y)
    glEnd()
def d_line(x1,y1,x2,y2):
    zone=f_zone(x1,y1,x2,y2)
    x1_prime,y1_prime=convert_z0(x1,y1,zone)
    x2_prime,y2_prime=convert_z0(x2,y2,zone)
    dx=x2_prime-x1_prime
    dy=y2_prime-y1_prime
    d_init=2*dy-dx
    E_inc=2*dy
    NE_inc=2*(dy-dx)
    x,y=x1_prime,y1_prime
    while x<=x2_prime:
        o_x,o_y=back_original(x,y,zone)
        pixel(o_x,o_y)
        if d_init>0:
            y+=1
            d_init+=NE_inc
        else:
            d_init+=E_inc
        x+=1
def diamond(xc,yc,size):
    t=(xc,yc+size)
    r=(xc+size,yc)
    b=(xc,yc-size)
    l=(xc-size,yc)
    d_line(*t,*r)
    d_line(*r,*b)
    d_line(*b,*l)
    d_line(*l,*t)
def catch(x,y,w,h):
    l_t=(x,y+h)
    r_t=(x+w,y+h)
    r_b=(x+w-10,y)
    l_b=(x+10,y)
    d_line(*l_t,*r_t)
    d_line(*r_t,*r_b)
    d_line(*r_b,*l_b)
    d_line(*l_b,*l_t)

def but_re(x,y):
    glColor3f(0.0,1.0,1.0)
    d_line(x+80,y+15,x+20,y+25)
    d_line(x+80,y+15,x+20,y+5)
def but_pause(x,y,play):
    glColor3f(1.0,0.75,0.0)
    if play:
        d_line(x+20,y+5,x+20,y+25)
        d_line(x+30,y+5,x+30,y+25)
    else:
        d_line(x+20,y+5,x+20,y+25)
        d_line(x+20,y+25,x+35,y+15)
        d_line(x+35,y+15,x+20,y+5) 
def but_ex(x,y):
    glColor3f(1.0,0.0,0.0)
    d_line(x+20,y+5,x+40,y+25)
    d_line(x+20,y+25,x+40,y+5)
def check_collision():
    global score,diamond_s,diamond_x,speed,diamond_c
    diamond_hf_s=20
    catch_he=20
    catch_y=50
    if (catch_x<diamond_x<catch_x+80 and diamond_s-diamond_hf_s<=catch_y+catch_he):
        score+=1
        print("Score:",score)
        diamond_s=h-100
        speed+=10
        diamond_c=[random.random(),random.random(),random.random()]
        diamond_x=random.randint(100,w-100)
def update():
    global diamond_s,speed,l_time,g_over,pauss
    if g_over or pauss:
        return
    
    curr_time=time.time()
    del_time=curr_time-l_time
    l_time=curr_time
    speed+=acc*del_time
    diamond_s-=speed*del_time
    if diamond_s<0:
       g_over=True
       print("Game finish!Your score:",score)
       return
    check_collision()
    glutPostRedisplay()

def sp_key(key,x,y):
    global catch_x
    if  key==GLUT_KEY_LEFT:
        catch_x=max(0,catch_x-catch_s)
    elif key==GLUT_KEY_RIGHT:
        catch_x=min(w-80,catch_x+catch_s)
    glutPostRedisplay()
def mouse(button,state,x,y):
    global g_over,pauss,score,diamond_s,speed,l_time,diamond_x,diamond_c,catch_x
    if button==GLUT_LEFT_BUTTON and state==GLUT_DOWN:
        y=h-y
        if s_x<=x<=s_x+but_w and top<=y<=top+but_h:
            g_over=False
            pauss=False
            score=0
            diamond_s=h-100
            speed=100
            diamond_x=random.randint(100,w-100)
            diamond_c=[1.0,1.0,1.0]
            catch_x=w//2-40
            l_time=time.time()
            print ("restart")
        elif s_x+120<=x<=s_x+120+but_w and top<=y<=top+but_h:
            pauss=not pauss
            if pauss:
              print("paused")
            else:
              print("resumed")
        elif s_x+240<=x<=s_x+240+but_w and top<=y<=top+but_h:
           import tkinter as tk
           from tkinter import messagebox
           r=tk.Tk()
           r.withdraw()
           msg=f"Goodbye! your Score:{score}"
           messagebox.showinfo("Game Over",msg)
           r.destroy()
           glutLeaveMainLoop()
           sys.exit(0)

def display():
    glClear(GL_COLOR_BUFFER_BIT)
    but_re(s_x,top)    
    but_pause(s_x+120,top,not pauss)  
    but_ex(s_x+240,top)    
    glColor3f(*diamond_c)
    diamond(diamond_x,int(diamond_s), 20)
    if g_over:
        glColor3f(1.0, 0.0, 0.0) 
    else:
        glColor3f(1.0, 1.0, 1.0)
    catch(catch_x, 50, 80, 20)
    glFlush()
def init():
    glClearColor(0.0,0.0,0.0,1.0)
    glColor3f(1.0,1.0,1.0)
    gluOrtho2D(0,w,0,h)
glutInit(sys.argv)
glutInitDisplayMode(GLUT_SINGLE|GLUT_RGB)
glutInitWindowSize(w,h)
glutInitWindowPosition(100,100)
glutCreateWindow(b"Diamond and catcher")
init()
glutDisplayFunc(display)
glutIdleFunc(update)
glutSpecialFunc(sp_key)
glutMouseFunc(mouse)
glutMainLoop()




