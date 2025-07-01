import { useContext, useState } from "react";

import { AxiosError } from "axios";

import { Server } from "../../../../models/response/MainResponse";
import MainService from "../../../../services/MainService";
import { context } from "../../../..";
import SadEmoji from "../../../icons/SadEmoji";
import ServersComponent from "./ServersComponent/ServersComponent";
import Menu from "../Menu/Menu";
import "./ServerSystem.css";


interface Prop {
    setSelected: (server: Server) => void
}


export default function ServerSystem({ setSelected }: Prop) {
    const { user_store }                = useContext(context);

    const [globalError, setGlobalError] = useState<string | null>(null);
    const [servers, setServers]         = useState<Server[]>([]);

    function letEffectFunction(page: number, limit: number, retry: boolean = false) {
        MainService.Server.server((page - 1) * limit, limit).then((response) => {
            setServers(response.data);
            return;
        }).catch((error: unknown) => {
            if (error instanceof AxiosError) {
                if (error.status === 401) {
                    if (retry) {
                        setGlobalError("Неизвестная ошибка с авторизацией...");
                        return;
                    }

                    user_store.refresh().then(() => {
                        letEffectFunction(page, limit, true);
                    });

                    return;
                }

                setGlobalError("Основной сервер не отвечает...");
                return;
            }

            setGlobalError("Неизвестная ошибка...")
        });
    }

    const MainRender = (
        <>
        { globalError === null ?
            <ServersComponent servers={servers} setSelected={setSelected}/>
        :
            <div id="server-system-error">
                <p id="p-error">Ошибка: { globalError }</p>
                <SadEmoji/>
            </div>
        }
        </>
    );

    return (
        <Menu
            limit={ 10 }
            MainRender={ MainRender }
            currentPageLength={ servers.length }
            letEffectFunction={ letEffectFunction }
        />
    );
}
