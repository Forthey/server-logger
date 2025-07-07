import { AxiosResponse } from "axios";

import getAxiosInstance from "../axios_base/axiosFabric";
import AuthResponse from "../models/response/AuthResponse";
import IUser from "../models/User";
import ConfigFabric from "../utils/config";


export default class AuthService {
    static auth = getAxiosInstance((new ConfigFabric()).getConfig().auth_service.url);

    static async register(email: string, password: string) {
        return AuthService.auth.post("/register", {
            email: email,
            password: password,
        });
    }

    static async login(email: string, password: string): Promise<AxiosResponse<AuthResponse>> {
        return AuthService.auth.post<AuthResponse>("/login", {
            email: email,
            password: password
        });
    }

    static async me(): Promise<AxiosResponse<IUser>> {
        return AuthService.auth.get<IUser>("/me");
    }

    static async all(): Promise<AxiosResponse<IUser[]>> {
        return AuthService.auth.get<IUser[]>("/all");
    }

    static async change_status(id: number) {
        return AuthService.auth.patch(`/change_status/${id}`);
    }

    static async refresh(): Promise<AxiosResponse<AuthResponse>> {
        return AuthService.auth.patch<AuthResponse>("/refresh");
    }

    static async logout() {
        return AuthService.auth.delete("/logout");
    }
}
