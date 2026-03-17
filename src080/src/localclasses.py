import pygame
import os
import sys
from pygame.locals import *
from localdefs import *
import random
import TowerAbilities
import math

class Enemy():
    def __init__(self,wave,letter):
        self.imgindex = int(mapvar.mapdict['wave'+str(wave)+letter][6])
        self.image = EnemyImageArray[self.imgindex][0]
        self.curnode = 0
        self.distance = 0
        if letter=='a':
            self.movelist = mapvar.pointmovelists[0][:]
        elif letter=='b':
            self.movelist = mapvar.pointmovelists[1][:]
        elif letter=='c':
            self.movelist = mapvar.pointmovelists[2][:]
        elif letter=='d':
            self.movelist = mapvar.pointmovelists[3][:]
        self.rect = self.image.get_rect(center=(self.movelist[self.curnode]))
        enemylist.append(self)
        self.cost = mapvar.mapdict['wave'+str(wave)+letter][5]
        self.health = mapvar.mapdict['wave'+str(wave)+letter][2]
        self.speed = mapvar.mapdict['wave'+str(wave)+letter][3]
        self.starthealth = self.health
        self.startspeed = self.speed
        self.route = 1
        self.slowtimers = list()
        self.slowpercent = 1.0
        self.holdcentx = self.rect.centerx*1.0
        self.holdcenty = self.rect.centery*1.0
        self.poisontimer = None
        self.armor = mapvar.mapdict['wave'+str(wave)+letter][4]
    def takeTurn(self,frametime):
        self.workSlowTimers(frametime)
        self.move(frametime)
    def workSlowTimers(self,frametime):
        for st in self.slowtimers[:]:
            st.time -= frametime
            if st.time<=0:
                self.slowtimers.remove(st)
    def move(self,frametime):
        slowlist = [st.percent for st in self.slowtimers]
        slowlist.append(1)
        slowpercent = min(slowlist)
        moveamt = slowpercent*frametime
        for i in range(int(self.speed*30)):
            if mapvar.baserect.colliderect(self.rect):
                enemylist.remove(self)
                player.health -= 1
                if player.health<=0:
                    player.die()
                mapvar.wavesSinceLoss = 0
                return
            if self.rect.collidepoint(self.movelist[self.curnode+1]):
                self.curnode+=1
            if self.movelist[self.curnode+1][0]>self.rect.centerx:
                self.distance+=moveamt
                self.holdcentx+=moveamt
                self.image = EnemyImageArray[self.imgindex][0]
                self.rect.centerx = int(self.holdcentx)
            elif self.movelist[self.curnode+1][0]<self.rect.centerx:
                self.distance+=moveamt
                self.holdcentx-=moveamt
                self.image = EnemyImageArray[self.imgindex][2]
                self.rect.centerx = int(self.holdcentx)
            elif self.movelist[self.curnode+1][1]>self.rect.centery:
                self.distance+=moveamt
                self.holdcenty+=moveamt
                self.image = EnemyImageArray[self.imgindex][3]
                self.rect.centery = int(self.holdcenty)
            elif self.movelist[self.curnode+1][1]<self.rect.centery:
                self.distance+=moveamt
                self.holdcenty-=moveamt
                self.image = EnemyImageArray[self.imgindex][1]
                self.rect.centery = int(self.holdcenty)
    def checkHealth(self):
        if self.health<=0:
            self.die()
    def die(self):
        explosions.append(self.rect)
        if self in enemylist:
            enemylist.remove(self)
        player.money+=(self.cost)

class Tower():
    def __init__(self,tl):
        self.rangeMod = 0
        self.damageMod = 0
        self.timeMod = 0
        self.targetTimer = 0
        player.money-=self.cost
        self.rect = self.image.get_rect(topleft=tl)
        towerlist.append(self)
        self.totalspent = self.cost
        self.abilities = list()
        self.buttonlist = list()
        self.upgrades = list()
        self.reload()
    def genButtons(self,screen):
        font = pygame.font.Font(None,20)
        abilitylist = [i for i in TowerAbilities.TowerAbilityList if (i.doesFit(self) and (i.shortname in player.modDict['towerAbilities']))]
        buttonnum = len(abilitylist)
        if buttonnum:
            inddeg = (2.0*math.pi)/buttonnum
            self.buttonlist = list()
            radius = 50

            for ind,ta in enumerate(abilitylist):
                try:taimg = imgLoad(os.path.join("upgradeicons",ta.shortname+".jpg"))
                except:
                    taimg = pygame.Surface((20,20))
                    taimg.fill((90,90,255))
                tarect = pygame.Rect((0,0),(20,20))
                tarect.center=(self.rect.centerx,self.rect.centery)
                tarect.move_ip(radius*math.cos((ind+1)*inddeg),radius*math.sin((ind+1)*inddeg))
                info = font.render("%s: -%dcr" % (ta.name,ta.cost(self)),1,(0,0,0))
                infopos = info.get_rect(center=(self.rect.centerx+(radius+info.get_width()+10)*math.cos((ind+1)*inddeg),self.rect.centery+(radius+info.get_height()+10)*math.sin((ind+1)*inddeg)))
                infopos.left=max(0,infopos.left)
                infopos.right=min(scrwid,infopos.right)
                infopos.top=max(0,infopos.top)
                infopos.bottom=min(scrhei,infopos.bottom)
                self.buttonlist.append((taimg,tarect,info,infopos,ta.apply))
    def takeTurn(self,frametime,screen):
        self.targetTimer -= frametime
        if self.targetTimer<=0:
            enemypoint = self.target()
            #If the tower shot an enemy, highlight the tower and restart
            #the turncounter.
            if enemypoint:
                temp = self.image.copy()
                temp.fill((255,255,255))
                screen.blit(temp,self.rect)
                self.targetTimer=self.startTargetTimer
                #Enemypoint will be 1 if a slow tower hits (not yet implemented)
                #otherwise, if the option is turned on, draw a line from the
                #tower to the enemy it hit.
                if enemypoint is not 1:
                    pygame.draw.line(screen,(255,255,255),self.rect.center,enemypoint)
    def target(self):
        for enemy in sorted(enemylist,key=(lambda x: x.distance),reverse=True):
            if math.sqrt((self.rect.centerx-enemy.rect.centerx)**2+(self.rect.centery-enemy.rect.centery)**2)<=self.range:
                self.hitEnemy(enemy)
                enemy.checkHealth()
                return enemy.rect.center
        return 0
    def hitEnemy(self,enemy):
        enemy.health -= max(self.damage()-enemy.armor,0)

class FighterTower(Tower):
    basecost = 25
    baserange = 2*squsize
    basedamage = 12.5
    basetime = 1.25
    def __init__(self,tl):
        self.cost = self.basecost*(1-player.modDict['towerCostMod'])*(1-player.modDict['fighterCostMod'])
        self.tempimage = imgLoad(os.path.join('towerimgs','Fighter','1.png'))
        self.image = self.tempimage.copy()
        self.image.fill((255,255,255,50))
        self.image.blit(self.tempimage,(0,0))
        Tower.__init__(self,tl)
    def reload(self):
        self.range = (self.baserange+self.rangeMod)*(1+player.modDict['towerRangeMod'])*(1+player.modDict['fighterRangeMod'])
        self.damAmt = (self.basedamage+self.damageMod)*(1+player.modDict['towerDamageMod'])*(1+player.modDict['fighterDamageMod'])
        self.startTargetTimer = (self.basetime-self.timeMod)*(1-player.modDict['towerSpeedMod'])*(1-player.modDict['fighterSpeedMod'])
    def damage(self):
        return self.damAmt

class ArcherTower(Tower):
    basecost = 25
    baserange = 3*squsize
    basedamage = 20.0/3.0
    basetime = 1.0
    def __init__(self,tl):
        self.cost = self.basecost*(1-player.modDict['towerCostMod'])*(1-player.modDict['archerCostMod'])
        self.tempimage = imgLoad(os.path.join('towerimgs','Archer','1.png'))
        self.image = self.tempimage.copy()
        self.image.fill((255,255,255,50))
        self.image.blit(self.tempimage,(0,0))
        Tower.__init__(self,tl)
    def reload(self):
        self.range = (self.baserange+self.rangeMod)*(1+player.modDict['towerRangeMod'])*(1+player.modDict['archerRangeMod'])
        self.damAmt = (self.basedamage+self.damageMod)*(1+player.modDict['towerDamageMod'])*(1+player.modDict['archerDamageMod'])
        self.startTargetTimer = (self.basetime-self.timeMod)*(1-player.modDict['towerSpeedMod'])*(1-player.modDict['archerSpeedMod'])
    def damage(self):
        return self.damAmt

class MageTower(Tower):
    basecost = 25
    baserange = 1*squsize
    basedamage = 10
    basetime = 0.5
    def __init__(self,tl):
        self.cost = self.basecost*(1-player.modDict['towerCostMod'])*(1-player.modDict['mageCostMod'])
        self.tempimage = imgLoad(os.path.join('towerimgs','Mage','1.png'))
        self.image = self.tempimage.copy()
        self.image.fill((255,255,255,50))
        self.image.blit(self.tempimage,(0,0))
        Tower.__init__(self,tl)
    def reload(self):
        self.range = (self.baserange+self.rangeMod)*(1+player.modDict['towerRangeMod'])*(1+player.modDict['mageRangeMod'])
        self.damAmt = (self.basedamage+self.damageMod)*(1+player.modDict['towerDamageMod'])*(1+player.modDict['mageDamageMod'])
        self.startTargetTimer = (self.basetime-self.timeMod)*(1-player.modDict['towerSpeedMod'])*(1-player.modDict['mageSpeedMod'])
    def damage(self):
        return self.damAmt

class Icon():
    def __init__(self,type):
        self.type = type
        self.base = "Tower"
        iconlist.append(self)
        try:
            self.img = imgLoad(os.path.join('towerimgs',type,'1.png'))
        except:
            self.img = imgLoad(os.path.join('towerimgs','Basic','1.png'))
        self.rect = self.img.get_rect(left=len(iconlist)*(25)-20,centery=scrhei-self.img.get_height()+5)
