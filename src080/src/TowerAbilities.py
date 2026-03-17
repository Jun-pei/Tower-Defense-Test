from localdefs import player,towerlist

class TowerAbility:
    pass

class Sell(TowerAbility):
    name = "Sell"
    shortname = "Sell"
    @classmethod
    def cost(cls,tower):
        return -1*(tower.totalspent*(0.5+player.modDict['towerSellMod']))
    @classmethod
    def doesFit(cls,tower):
        return True
    @classmethod
    def apply(cls,tower):
        player.money+=(tower.totalspent/2.0)
        towerlist.remove(tower)
        return True

class ExtraDamage1(TowerAbility):
    name = "15% +Damage"
    shortname = "ExtraDamage1"
    @classmethod
    def cost(cls,tower):
        return 10
    @classmethod
    def doesFit(cls,tower):
        return (cls not in tower.upgrades)
    @classmethod
    def apply(cls,tower):
        if player.money>=cls.cost(tower):
            player.money-=cls.cost(tower)
            tower.damageMod += 0.15*tower.basedamage
            tower.reload()
            tower.upgrades.append(cls)
            return True
        return False

class ExtendRange1(TowerAbility):
    name = "150% Range"
    shortname = "ExtendRange1"
    @classmethod
    def cost(cls,tower):
        return 15
    @classmethod
    def doesFit(cls,tower):
        return (cls not in tower.upgrades)
    @classmethod
    def apply(cls,tower):
        if player.money>=cls.cost(tower):
            player.money-=cls.cost(tower)
            tower.rangeMod += 0.5*tower.baserange
            tower.reload()
            tower.upgrades.append(cls)
            return True
        else:
            print ("Not enout money!")
            return False

TowerAbilityList = list([Sell,ExtraDamage1,ExtendRange1])
