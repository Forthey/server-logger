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
  private static instance: Config | null = null;

  private async loadConfig() {
    try {
      const response = await fetch("/config.json");

      if (!response.ok) {
        throw new Error("Config not found");
      }
      
      const loadedConfig = await response.json() as Config;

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
    if (ConfigFabric.instance === null) {
      this.loadConfig();
    }

    return this;
  }

  getConfig(): Config {
    if (ConfigFabric.instance === null) {
      return DEFAULT_CONFIG;
    }

    return ConfigFabric.instance;
  }
};


export default ConfigFabric;
