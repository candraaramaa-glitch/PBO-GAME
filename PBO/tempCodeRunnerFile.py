import pygame
import random
import os

pygame.init()

# =====================
# 🔧 CONFIG
# =====================
WIDTH, HEIGHT = 600, 800
FPS = 60

PLAYER_SPEED = 7
BULLET_SPEED = 13
SHOOT_DELAY = 18

# =====================
# 🎯 HUD CONTROL
# =====================
LOGO_SIZE = 1000
HUD_SIZE = 700

LOGO_POS = (-210, 5)
START_POS = (-50, 230)
QUIT_POS = (-50, 275)

RESTART_POS = (-50, 200)
HOME_POS = (-50, 250)

# =====================
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font_small = pygame.font.Font(None, 28)

STATE_MENU = 0
STATE_GAME = 1
STATE_OVER = 2
state = STATE_MENU

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")

# =====================
# LOAD IMAGE
# =====================
def load(name, alpha=False):
    path = os.path.join(ASSETS, name)
    if not os.path.exists(path):
        print("MISSING:", name)
        s = pygame.Surface((50,50))
        s.fill((255,0,255))
        return s
    return pygame.image.load(path).convert_alpha() if alpha else pygame.image.load(path).convert()

def scale_img(img, w):
    ratio = w / img.get_width()
    h = int(img.get_height() * ratio)
    return pygame.transform.scale(img, (w, h))

# =====================
# BACKGROUND
# =====================
bg_raw = load("bg.png")
bg = pygame.transform.scale(bg_raw, (WIDTH, int(bg_raw.get_height()*WIDTH/bg_raw.get_width())))
bg_y = 0

def draw_bg():
    global bg_y
    bg_y += 0.5
    if bg_y >= bg.get_height():
        bg_y = 0
    screen.blit(bg,(0,bg_y))
    screen.blit(bg,(0,bg_y-bg.get_height()))

# =====================
# HUD
# =====================
logo = scale_img(load("logo.png", True), LOGO_SIZE)
btn_start = scale_img(load("btn_start.png", True), HUD_SIZE)
btn_quit = scale_img(load("btn_quit.png", True), HUD_SIZE)
btn_home = scale_img(load("btn_home.png", True), HUD_SIZE)
btn_restart = scale_img(load("btn_restart.png", True), HUD_SIZE)

# =====================
# PLAYER
# =====================
sheet = load("player_sheet.png", True)

def frames(sheet,row,total):
    arr=[]
    for i in range(total):
        f=pygame.Surface((32,32),pygame.SRCALPHA)
        f.blit(sheet,(0,0),(i*32,row*32,32,32))
        arr.append(pygame.transform.scale(f,(64,64)))
    return arr

idle=frames(sheet,0,4)
right=frames(sheet,1,4)
left=frames(sheet,2,4)
explode_p=frames(sheet,3,6)

# =====================
# ENEMY
# =====================
enemy_sheet = load("enemy_1_sheet.png", True)
enemy_img = pygame.transform.scale(enemy_sheet.subsurface((0,0,32,32)),(50,50))

# =====================
# EXPLOSION
# =====================
exp_sheet = load("explosion_enemy_sheet.png", True)
exp_enemy=[]
for i in range(6):
    f=pygame.Surface((32,32),pygame.SRCALPHA)
    f.blit(exp_sheet,(0,0),(i*32,0,32,32))
    exp_enemy.append(pygame.transform.scale(f,(50,50)))

# =====================
# CLASS
# =====================
class Player:
    def __init__(self):
        self.x=WIDTH//2-32
        self.y=HEIGHT-120
        self.s=PLAYER_SPEED
        self.state="idle"
        self.f=0
        self.img=idle[0]

    def move(self,k):
        if self.state=="explode": return
        moving=False

        if k[pygame.K_LEFT] and self.x > 0:
            self.x -= self.s
            self.state="left"
            moving=True

        if k[pygame.K_RIGHT] and self.x < WIDTH-64:
            self.x += self.s
            self.state="right"
            moving=True

        if k[pygame.K_UP] and self.y > 0:
            self.y -= self.s
            moving=True

        if k[pygame.K_DOWN] and self.y < HEIGHT-120:
            self.y += self.s
            moving=True

        if not moving:
            self.state="idle"

    def update(self):
        self.f+=0.2
        anim={"idle":idle,"right":right,"left":left,"explode":explode_p}[self.state]
        if self.f>=len(anim):
            if self.state=="explode":
                return "done"
            self.f=0
        self.img=anim[int(self.f)]

    def draw(self):
        screen.blit(self.img,(self.x,self.y))

class Enemy:
    def __init__(self,lvl):
        self.x=random.randint(0,WIDTH-50)
        self.y=-50
        self.type=random.choice(["normal","zigzag","chase"])
        self.s=random.uniform(2,3)+(lvl*0.4)
        self.dead=False
        self.f=0
        self.dir=1

    def move(self,player):
        if self.dead: return
        self.y+=self.s

        if self.type=="zigzag":
            self.x+=self.dir*3
            if self.x<=0 or self.x>=WIDTH-50:
                self.dir*=-1

        elif self.type=="chase":
            if player.x < self.x: self.x-=1.5
            elif player.x > self.x: self.x+=1.5

    def draw(self):
        if not self.dead:
            screen.blit(enemy_img,(self.x,self.y))
        else:
            self.f+=0.3
            if self.f<len(exp_enemy):
                screen.blit(exp_enemy[int(self.f)],(self.x,self.y))

class Bullet:
    def __init__(self,x,y,dx=0,color=(0,255,255)):
        self.x=x
        self.y=y
        self.dx=dx
        self.speed=BULLET_SPEED
        self.color=color

    def move(self):
        self.y-=self.speed
        self.x+=self.dx

    def draw(self):
        pygame.draw.circle(screen,self.color,(int(self.x),int(self.y)),5)
        pygame.draw.circle(screen,(255,255,255),(int(self.x),int(self.y)),2)

# =====================
# DATA
# =====================
def reset():
    global p,enemies,bullets,score,xp,lvl,xpmax,shoot_timer
    p=Player()
    enemies=[]
    bullets=[]
    score=0
    xp=0
    lvl=1
    xpmax=100
    shoot_timer=0

def xp_bar():
    pygame.draw.rect(screen,(80,80,80),(20,50,200,15))
    pygame.draw.rect(screen,(0,255,0),(20,50,(xp/xpmax)*200,15))
    screen.blit(font_small.render(f"Lv {lvl}",1,(255,255,0)),(20,70))

# =====================
reset()
run=True

while run:

    draw_bg()

    if state==STATE_MENU:
        screen.blit(logo, LOGO_POS)
        screen.blit(btn_start, START_POS)
        screen.blit(btn_quit, QUIT_POS)

    elif state==STATE_OVER:
        screen.blit(btn_restart, RESTART_POS)
        screen.blit(btn_home, HOME_POS)

    for e in pygame.event.get():
        if e.type==pygame.QUIT:
            run=False

        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_q:
                run=False

            if state==STATE_MENU and e.key==pygame.K_SPACE:
                reset(); state=STATE_GAME

            elif state==STATE_GAME:
                if e.key==pygame.K_ESCAPE:
                    state=STATE_MENU

            elif state==STATE_OVER:
                if e.key==pygame.K_r:
                    reset(); state=STATE_GAME
                if e.key==pygame.K_ESCAPE:
                    state=STATE_MENU

    if state==STATE_GAME:

        keys=pygame.key.get_pressed()
        p.move(keys)

        shoot_timer+=1
        if shoot_timer>=SHOOT_DELAY:
            shoot_timer=0
            center=p.x+32

            weapon_lvl = (lvl-1)//2

            if weapon_lvl==0:
                bullets.append(Bullet(center,p.y,0,(0,255,255)))

            elif weapon_lvl==1:
                bullets.append(Bullet(center,p.y,-2,(0,255,0)))
                bullets.append(Bullet(center,p.y,2,(0,255,0)))

            elif weapon_lvl==2:
                bullets.append(Bullet(center,p.y,0,(255,255,0)))
                bullets.append(Bullet(center,p.y,-3,(255,255,0)))
                bullets.append(Bullet(center,p.y,3,(255,255,0)))

            else:
                bullets.append(Bullet(center,p.y,0,(255,0,0)))
                bullets.append(Bullet(center,p.y,-4,(255,0,0)))
                bullets.append(Bullet(center,p.y,4,(255,0,0)))
                bullets.append(Bullet(center,p.y,-2,(255,0,0)))
                bullets.append(Bullet(center,p.y,2,(255,0,0)))

        if random.randint(1,max(20,50-lvl*5))==1:
            enemies.append(Enemy(lvl))

        for en in enemies[:]:
            en.move(p)
            if en.y>HEIGHT:
                enemies.remove(en)

            if not en.dead and p.state!="explode" and pygame.Rect(en.x,en.y,50,50).colliderect((p.x,p.y,64,64)):
                p.state="explode"; p.f=0

        for b in bullets[:]:
            b.move()

            if b.y<0:
                if b in bullets:
                    bullets.remove(b)
                continue

            for en in enemies:
                if not en.dead and pygame.Rect(b.x-5,b.y-5,10,10).colliderect((en.x,en.y,50,50)):
                    en.dead=True
                    if b in bullets:
                        bullets.remove(b)
                    score+=10; xp+=10
                    break

        for en in enemies[:]:
            if en.dead and en.f>=len(exp_enemy):
                enemies.remove(en)

        if xp>=xpmax:
            lvl+=1
            xp=0
            xpmax=int(xpmax*1.5)

        res=p.update()
        if p.state=="explode" and res=="done":
            state=STATE_OVER

        p.draw()
        for en in enemies: en.draw()
        for b in bullets: b.draw()

        screen.blit(font_small.render(f"Score: {score}",1,(255,255,255)),(20,20))
        xp_bar()

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()