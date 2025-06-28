import { AxiosResponse } from "axios";

import auth from "../axios_base/auth";
import AuthResponse from "../models/response/AuthResponse";
import IUser from "../models/User";


export default class AuthService {
    static async register(email: string, password: string) {
        return auth.post("/register", {
            email: email,
            password: password,
        });
    }

    static async login(email: string, password: string): Promise<AxiosResponse<AuthResponse>> {
        return auth.post<AuthResponse>("/login", {
            email: email,
            password: password
        });
    }

    static async me(): Promise<AxiosResponse<IUser>> {
        return auth.get<IUser>("/me");
    }

    static async refresh(): Promise<AxiosResponse<AuthResponse>> {
        return auth.patch<AuthResponse>("/refresh");
    }

    static async logout() {
        return auth.delete("/logout");
    }
}
