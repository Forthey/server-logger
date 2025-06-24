import { AxiosResponse } from "axios";

import auth from "../utils/axios.base";
import AuthResponse from "../models/response/AuthResponse";
import IUser from "../models/IUser";


export default class AuthService {
    static async register(email: string, password: string) {
        return auth.post("/user/register", {
            email: email,
            password: password,
        });
    }

    static async login(email: string, password: string): Promise<AxiosResponse<AuthResponse>> {
        return auth.post<AuthResponse>("/user/login", {
            email: email,
            password: password
        });
    }

    static async me(): Promise<AxiosResponse<IUser>> {
        return auth.get<IUser>("/user/me");
    }

    static async refresh(): Promise<AxiosResponse<AuthResponse>> {
        return auth.post<AuthResponse>("/token/refresh");
    }

    static async logout() {
        return auth.post("/user/logout");
    }
}
