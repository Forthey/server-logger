import axios, { AxiosError, AxiosInstance } from "axios";

import ConfigFabric from "../utils/config";


const axiosCache = new Map<string, AxiosInstance>();
const config = (new ConfigFabric()).getConfig();


function logError(error: any, type: number) {
    console.log(`[${type}] Unexceptional error:`);
    console.log(error);
    
    throw error;
}


async function updateTokens() {
    const response = await axios.patch(`${config.auth_service.url}/refresh`, {}, { withCredentials: true });

    localStorage.setItem("access_token", response.data.access_token);
}


function getAxiosInstance(url: string): AxiosInstance {
    const value = axiosCache.get(url); 
    
    if (value === undefined) {
        const instance = axios.create({
            withCredentials: true,
            baseURL: url,
        });

        instance.interceptors.request.use((config) => {
            config.headers.Authorization = `Bearer ${localStorage.getItem("access_token")}`;
            
            return config;
        });

        instance.interceptors.response.use((config) => {
            return config;
        }, async (exception) => {
            const request = exception.config;

            if (request._isRetry || !(exception instanceof AxiosError && exception.status === 401)) {
                logError(exception, 1);
            }

            request._isRetry = true;

            try {
                await updateTokens();
            } catch (anotherException) {
                logError(anotherException, 2);
            }
            
            return instance.request(request);
        });

        axiosCache.set(url, instance);

        return instance;
    }

    return value;
}


export default getAxiosInstance;
