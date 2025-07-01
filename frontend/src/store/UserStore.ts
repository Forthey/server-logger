import { makeAutoObservable } from "mobx";

import { AxiosError } from "axios";
import AuthService from "../services/AuthService";
import IUser from "../models/User";


export default class UserStore {
    user = {} as IUser;
    is_auth = false;

    constructor() {
        makeAutoObservable(this);
    }

    public get_user(): IUser {
        return this.user;
    }

    public set_auth(value: boolean) {
        this.is_auth = value; 
    }

    public set_user(value: IUser) {
        this.user = value;
    }

    private set_access_token(access_token: string | null) {
        if (access_token === null) {
            localStorage.removeItem("access_token");
            return;
        }
        
        localStorage.setItem("access_token", access_token);
    }

    async me(): Promise<string | null> {
        try {
            const response = await AuthService.me();
            this.set_user(response.data);
        } catch (exception) {
            console.log(`Ошибка получения данных о пользователе:\n`);
            console.log(exception);
        }

        return null;
    }

    async login(email: string, password: string): Promise<string | null> {
        if (this.is_auth) {
            this.clear()
        }

        try {
            const response = await AuthService.login(email, password);
            this.set_access_token(response.data.access_token);
            this.set_auth(true);
        } catch (exception: unknown) {
            if (!(exception instanceof AxiosError)) {
                return "Несетевая ошибка...";
            }

            switch (exception.status) {
                case 422:
                    return "Неверный логин или пароль";
                case 500:
                    return "Ошибка на сервере...";
            }
            
            console.log("Неожиданная ошибка авторизации:");
            console.log(exception);
            
            return "Неожиданная ошибка...";
        }

        let meResult = await this.me();

        if (meResult === null) {
            return meResult;
        }

        return "Что-то пошло не так...";
    }

    async registration(email: string, password: string): Promise<string | null> {
        try {
            await AuthService.register(email, password);
        } catch (exception) {
            if (!(exception instanceof AxiosError)) {
                return "Несетевая ошибка...";
            }

            switch (exception.status) {
                case 400:
                    return "Пользователь с таким логином/почтой уже существует";
                case 500:
                    return "Ошибка на сервере...";
            }

            console.log(exception);
            return "Неожиданная ошибка...";
        }

        let loginResult = await this.login(email, password);

        if (loginResult === null) {
            return loginResult;
        }

        return "Что-то пошло не так...";
    }

    clear() {
        this.set_access_token(null);
        this.set_user({} as IUser);
        this.set_auth(false);
    }

    async logout(): Promise<string | null> {
        let verdict: string | null = null;
        
        try {
            await AuthService.logout();
        } catch (exception) {
            if (!(exception instanceof AxiosError)) {
                verdict = "Несетевая ошибка...";
            } else if (exception.status === 500) {
                verdict = "Ошибка на сервере...";
            } else {
                verdict = "Неожиданная ошибка...";
            }

            console.log(exception);
        }

        this.clear();

        return verdict;
    }

    async refresh() {
        try {
            const response = await AuthService.refresh();
            this.set_access_token(response.data.access_token);
            this.set_auth(true);
        } catch (exception) {
            console.log(`Ошибка обновления токена:\n${exception}`);
            await this.logout();
            return;
        }

        await this.me();
    }
}
