interface BaseService {
  url: string;
}

export interface Config {
  auth_service: BaseService;
  main_service: BaseService;
}
