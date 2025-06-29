import { Config } from "../types/config";


const DEFAULT_CONFIG: Config = {
  auth_service: {
    url: "http://localhost:8080"
  },

  main_service: {
    url: "http://localhost:4040"
  }
};


class ConfigFabric {
  private static instance: Config = DEFAULT_CONFIG;

  private async loadConfig() {
    try {
      const request = new XMLHttpRequest();
      request.open('GET', '/config.json', false);
      request.send(null);

      if (request.status !== 200) {
        throw new Error("Config not found");
      }
      
      const loadedConfig = JSON.parse(request.responseText) as Config;

      ConfigFabric.instance = {
        ...DEFAULT_CONFIG,
        ...loadedConfig,
      };
    } catch (error) {
      console.error("Failed to load config, using defaults:", error);

      ConfigFabric.instance = DEFAULT_CONFIG;
    }
  }
  
  constructor() {
    if (ConfigFabric.instance === DEFAULT_CONFIG) {
      this.loadConfig();
    }

    return this;
  }

  getConfig(): Config {
    console.log(ConfigFabric.instance);
    
    return ConfigFabric.instance;
  }
};


export default ConfigFabric;
