import os.path
import math
import os
import sys
import pygame
import threading
import time
import Rewards
from sys import exit as sysexit
from pygame.locals import *

scrwid = 800 #Screen width.
scrhei = 600 #Screen height. Uses 4:3 ratio.
squsize = 20
class Map():
    def __init__(self):
        self.current = 1
        self.pathrectlist = None
        self.pointmovelist = None
        self.endrect = None
        self.mapdict = dict()
        self.pointmovelists = list()
        self.pathrectlists = list()
        self.wavesSinceLoss = 0
    def getmovelist(self):
        movelists = list()
        movelistnum = -1
        f = open(os.path.join('mapfiles',str(self.current),'movefile.txt'))
        line = f.readline().strip().split(',')
        self.basepoint = (int(line[0]),int(line[1]))

        for line in f.readlines():
            line = line.strip().split(',')
            if int(line[0])<0 or int(line[1])<0 or int(line[0])>(scrwid) or int(line[1])>(scrhei/squsize):
                movelists.append(list())
                movelistnum+=1
            movelists[movelistnum].append((int(line[0]),int(line[1])))

        for movelist in movelists:
            movelist.append(self.basepoint)
            pointmovelist = list([(point[0]*squsize+int(squsize/2.0),point[1]*squsize+int(squsize/2.0)) for point in movelist])
            pointmovelist.append((scrwid+squsize,scrhei+squsize))
            pathrectlist = list([pygame.Rect(pointmovelist[ind],(pointmovelist[ind+1][0]-pointmovelist[ind][0],pointmovelist[ind+1][1]-pointmovelist[ind][1])) for ind in range(len(pointmovelist)-2)])
            for rec in pathrectlist:
                rec.normalize()
            self.pointmovelists.append(pointmovelist)
            self.pathrectlists.append(pathrectlist)
            print ("Move List Generated")
    def getmapproperties(self):
        def mapPropertiesGen(self):
            f = open(os.path.join('mapfiles',str(self.current),'mapproperties.txt'))
            for line in f.readlines():
                if line[0]!='*':
                    line = line.strip().split('=')
                    linepro = line[1].strip().split(',')
                    yield line[0],[float(each.strip()) for each in linepro]
        self.mapdict = dict(mapPropertiesGen(self))
        print ("Map Properties Created")
    def backgroundGen(self,bgsize):
        print ("Generating Background")

        dp = imgLoad(os.path.join('backgroundimgs','roadsquare.jpg'))

        background = imgLoad(os.path.join('mapfiles',str(self.current),'background.jpg'))
        for pathnum in range(len(self.pointmovelists)):
            pathrectlist = self.pathrectlists[pathnum]
            pointmovelist = self.pointmovelists[pathnum]
            for rec in [pygame.Rect(x,y,squsize,squsize) for x in range(0,scrwid,squsize) for y in range(0,scrhei,squsize)]:
                if any([rec.collidepoint(point) for point in pointmovelist]):
                    background.blit(dp,rec)
                elif len(list([rect for rect in pathrectlist if rect.colliderect(rec)]))==2:
                    background.blit(dp,rec)
                else:
                    collideindex = rec.collidelist(pathrectlist)
                    if collideindex!=-1:
                        background.blit(dp,rec.move(0,0))
        self.baseimg = imgLoad(os.path.join('backgroundimgs','base.png'))
        self.baserect = self.baseimg.get_rect(center=(self.basepoint[0]*squsize+(0.5*squsize),self.basepoint[1]*squsize+(0.5*squsize)))
        print ("Background Generated")
        return background
    def loadMap(self,bgsize,mapname):
        self.current = mapname
        if os.path.exists(os.path.join('mapfiles',str(self.current))):
            self.getmovelist()
            self.getmapproperties()
            return self.backgroundGen(bgsize)
        else:
            print ("You Won!!!")
            sysexit(1)

mapvar = Map()

class Player():
    def __init__(self):
        self.name = "player"
        try:self.load()
        except:pass
        try:
            self.completedMaps = self.loadarray['completedMaps']
        except:
            self.completedMaps = ""

        self.health = 20
        self.money = 30
        self.abilities = list()

        self.modDict = dict()
        self.modDict['towerCostMod'] = 0
        self.modDict['towerRangeMod'] = 0
        self.modDict['towerDamageMod'] = 0
        self.modDict['towerSpeedMod'] = 0

        self.modDict['fighterCostMod'] = 0
        self.modDict['fighterRangeMod'] = 0
        self.modDict['fighterDamageMod'] = 0
        self.modDict['fighterSpeedMod'] = 0

        self.modDict['archerCostMod'] = 0
        self.modDict['archerRangeMod'] = 0
        self.modDict['archerDamageMod'] = 0
        self.modDict['archerSpeedMod'] = 0

        self.modDict['mageCostMod'] = 0
        self.modDict['mageRangeMod'] = 0
        self.modDict['mageDamageMod'] = 0
        self.modDict['mageSpeedMod'] = 0

        self.modDict['towerAbilities'] = set()
        self.modDict['towerSellMod'] = 0
        self.modDict['towerAccess'] = list(('Fighter','Archer','Mage'))

        if self.loadarray:
            for map in self.loadarray['completedMaps']:
                if len(map)>0:
                    eval("Rewards."+map+"(self)")
    def load(self):
        self.loadarray = dict()
        with open(self.name+".txt","r") as playerfile:
            for line in playerfile.readlines():
                var,val = line.split("=")
                if var=="currentHighScore":
                    self.loadarray[var]=float(val.strip())
                elif var=="completedMaps":
                    valarray = val.strip().split(",")
                    self.loadarray[var]=set(valarray)
    def save(self):
        with open(self.name+".txt","w") as playerfile:
            playerfile.write("completedMaps="+",".join(self.completedMaps)+"\n")
            print ("Saved!")
    def die(self):
        self.save()

player = Player()

enemylist = list()
towerlist = list()
bulletlist = list()
iconlist = list()
menulist = list()
explosions = list()
senderlist = list()
timerlist = list()

def imgLoad(img):
    file = os.path.join(img)
    image = pygame.image.load(file)
    image.convert_alpha()
    return image

def distance(first,second):
    return (math.sqrt((second.centerx-first.centerx)**2+(second.centery-first.centery)**2))

class SlowTimer():
    def __init__(self,percent,time):
        self.percent = percent
        self.time = time

class PoisonTimer(threading.Thread):
    def __init__(self,enemy,damage,seconds):
        threading.Thread.__init__(self)
        self.runtime = seconds
        self.dam = damage
        self.target = enemy
        enemy.poisontimer=self
        self.kill = False
    def run(self):
        sec = self.runtime*1.0
        while(sec>0):
            sec-=0.1
            time.sleep(0.1)
            if self.target.poisontimer == self or self.kill == True:
                if self.target.health>0:
                    self.target.health-=self.dam
                    if self.target.health<=0:
                        self.target.die()
                        return
                else:
                    return
            else:
                return
        if self.target.poisontimer == self:
            self.target.poisontimer = None

EnemyImageArray = list()
def genEnemyImageArray():
    for type in ["none","enemy","Speedy","Healthy","Armor"]:
        ia = list()
        try:enemyimage = imgLoad(os.path.join('enemyimgs',type+'.png'))
        except:enemyimage = imgLoad(os.path.join('enemyimgs','enemy.png'))
        ia.append(enemyimage)
        ia.append(pygame.transform.rotate(enemyimage,90))
        ia.append(pygame.transform.flip(enemyimage,True,False))
        ia.append(pygame.transform.rotate(enemyimage,-90))
        EnemyImageArray.append(ia)
