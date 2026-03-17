from localdefs import *
from localclasses import *
import pygame
from pygame.locals import *
import EventFunctions
import sys

def makeIcons():
    for tower in player.modDict['towerAccess']:
        Icon(tower)
    print ("Icon Object Created")

def tickAndClear(screen,clock,background):
    clock.tick(30)
    screen.blit(background,(0,0))

def workSenders(frametime):
    for sender in senderlist:
        sender.tick(frametime)

def workTowers(screen,frametime):
    for tower in towerlist:
        tower.takeTurn(frametime,screen)

def dispExplosions(screen):
    #Display any explosions in the queue, then remove them.
    for rect in explosions:
        screen.blit(imgLoad('explosion.png'),rect)
        explosions.remove(rect)

def dispText(screen,wavenum):
    #This displays the basic status at the top left.
    font = pygame.font.Font(None,20)
    text1 = font.render("Wave: %d |" % (wavenum),1,(0,0,0))
    textpos1 = text1.get_rect(left=10,top=5)
    text3 = font.render("Money: %d |" % (player.money),1,(0,0,0))
    textpos3 = text3.get_rect(left=10,top=textpos1.bottom+2)

    n = min(textpos1,textpos3,key=lambda k:k.right)
    x = max(textpos1,textpos3,key=lambda k:k.right)

    n.right = x.right

    text2 = font.render(" %d :Health" % (player.health),1,(0,0,0))
    textpos2 = text2.get_rect(left=textpos1.right,top=textpos1.top)
    text4 = font.render(" Press 'N' to send next wave!",1,(255,255,255))
    textpos4 = text4.get_rect(left=textpos3.right,top=textpos3.top)

    for i in range(1,5):
        screen.blit(eval("text"+str(i)),eval("textpos"+str(i)))

def workEnemies(screen,frametime):
    #Let the enemies do their thing. Move, draw to screen, draw health bars.
    for enemy in enemylist:
        enemy.takeTurn(frametime)
        screen.blit(enemy.image,enemy.rect)
        pygame.draw.line(screen, (0,0,0), (enemy.rect.left,enemy.rect.top-2), (enemy.rect.right,enemy.rect.top-2), 3)
        if enemy.poisontimer:
            pygame.draw.line(screen, (0,255,0), (enemy.rect.left,enemy.rect.top-2), (enemy.rect.left+(enemy.health*1.0/enemy.starthealth*1.0)*enemy.rect.width,enemy.rect.top-2), 3)
        else:
            pygame.draw.line(screen, (255,0,0), (enemy.rect.left,enemy.rect.top-2), (enemy.rect.left+(enemy.health*1.0/enemy.starthealth*1.0)*enemy.rect.width,enemy.rect.top-2), 3)

def dispStructures(screen):
    for struct in (towerlist):
        screen.blit(struct.image,struct.rect)

def selectedIcon(screen,selected):
    mouseat = roundRect(selected.img.get_rect(center=pygame.mouse.get_pos()))
    screen.blit(selected.img,mouseat)
    if selected.base == "Tower":
        rn = int(eval(selected.type+"Tower").baserange*(1+player.modDict['towerRangeMod'])*(1+player.modDict[selected.type.lower()+'RangeMod']))
        area = pygame.Surface((2*rn,2*rn),SRCALPHA)
        pygame.draw.circle(area,(255,0,0,75),(rn,rn),rn,0)
        screen.blit(area,mouseat.move((-1*rn,-1*rn)).center)

def selectedTower(screen,selected,mousepos):
    selected.genButtons(screen)
    for img,rect,info,infopos,cb in selected.buttonlist:
        screen.blit(img,rect)
        if rect.collidepoint(mousepos):
            screen.blit(info,infopos)
    def r():
        rn = int(selected.range)
        area = pygame.Surface((2*rn,2*rn),SRCALPHA)
        pygame.draw.circle(area,(255,255,255,85),(rn,rn),rn,0)
        screen.blit(area,selected.rect.move((-1*rn,-1*rn)).center)
    def s():
        st = 65
        area = pygame.Surface((2*st,2*st),SRCALPHA)
        pygame.draw.circle(area,(0,0,0,85),(st,st),st,0)
        screen.blit(area,selected.rect.move((-1*st,-1*st)).center)
    if selected.range<65:
        s()
        r()
    else:
        r()
        s()

def dispIcons(screen,mousepos,font):
    for icon in iconlist:
        screen.blit(icon.img,icon.rect)
        if icon.rect.collidepoint(mousepos):
            text = font.render("%s Tower (%d)" % (icon.type,eval(icon.type+"Tower").basecost*(1-player.modDict[icon.type.lower()+"CostMod"])*(1-player.modDict["towerCostMod"])),1,(0,0,0))
            textpos = text.get_rect(left=icon.rect.left,bottom=icon.rect.top-2)
            screen.blit(text,textpos)

def roundPoint(point):
    x = squsize*(point[0]/squsize)
    y = squsize*(point[1]/squsize)
    return (x,y)

def roundRect(rect):
    new = rect.copy()
    new.topleft = roundPoint((rect.centerx,rect.centery))
    return new

def workEvents(screen,selected,wavenum,Sender,speed):
    for event in pygame.event.get():
        if event.type == QUIT:
            sys.exit()
        elif event.type == MOUSEBUTTONUP:
            selected,mBUb = EventFunctions.mouseButtonUp(event, selected)
        else:
            keyinput = pygame.key.get_pressed()
            if keyinput[K_ESCAPE]:
                sys.exit()
            elif event.type==KEYDOWN and event.dict['key']==K_n:
                wavenum = EventFunctions.nextWave(event, wavenum, Sender)
            elif keyinput[K_f]:
                screen = pygame.display.set_mode((scrwid,scrhei),FULLSCREEN)
            elif keyinput[K_w]:
                screen = pygame.display.set_mode((scrwid,scrhei))
            elif keyinput[K_s]:
                player.save()
            elif keyinput[K_UP]:
                if speed<10:
                    speed+=1
                    print (speed)
            elif keyinput[K_DOWN]:
                if speed>1:
                    speed-=1
                    print (speed)
    return screen,selected,wavenum,speed