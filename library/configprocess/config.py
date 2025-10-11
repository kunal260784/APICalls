import yaml

class ConfigOperation:
    def __init__(self, config):
        self.config = config

    @property
    def config(self):
        return self.__config
    
    @config.setter
    def config(self, value):
        self.__config = value

    def getConfig(self):
        with open(self.config, 'r') as file:
            conf = yaml.safe_load(file)

        return conf
        
    def getApi(self):
        conf = self.getConfig()
        return conf['api']
    
    def getMarket(self):
        conf = self.getConfig()
        return conf['market']
    
    def setConfig(self, market):
        conf = self.getConfig()
        conf['market'] = market
        with open(self.config, 'w') as file:
            yaml.dump(conf, file) 

    def setBackupConfig(self):
        conf = self.getConfig()
        with open(self.config.replace('.yml',f'_bkp.yml'), 'w') as file:
            yaml.dump(conf, file)

    


