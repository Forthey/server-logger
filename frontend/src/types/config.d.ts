interface BaseService {
  url: string;
}

export interface Config {
  auth: BaseService;
  main: BaseService;
}
