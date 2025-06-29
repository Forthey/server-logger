import axios from "axios";

import ConfigFabric from "../utils/config";


const config = (new ConfigFabric()).getConfig();

export const BASE_URL: string = config.main_service.url;

const main = axios.create({
    withCredentials: true,
    baseURL: BASE_URL,
});

main.interceptors.request.use((config) => {
    config.headers["x-authorization"] = `Bearer ${localStorage.getItem("access_token")}`
    return config;
});

export default main;
