import axios from "axios";

import ConfigFabric from "../utils/config";


const config = (new ConfigFabric()).getConfig();

export const BASE_URL: string = config.auth_service.url;

const auth = axios.create({
    withCredentials: true,
    baseURL: BASE_URL,
});

auth.interceptors.request.use((config) => {
    config.headers.Authorization = `Bearer ${localStorage.getItem("access_token")}`
    return config;
});

export default auth;
