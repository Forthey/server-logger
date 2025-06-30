import { useContext, useState } from "react";

import { AxiosError } from "axios";

import { Server } from "../../../../models/response/MainResponse";
import MainService from "../../../../services/MainService";
import SadEmoji from "../../../icons/SadEmoji";
import ServersComponent from "./ServersComponent/ServersComponent";
import Menu from "../Menu/Menu";
import { context } from "../../../..";
import "./ServerSystem.css";


interface Prop {
    setSelected: (server: Server) => void
}


export default function ServerSystem({ setSelected }: Prop) {
    const { user_store } = useContext(context);

    const [globalError, setGlobalError] = useState<string | null>(null);
    const [servers, setServers]         = useState<Server[]>();

    function letEffectFunction(page: number, limit: number) {
        MainService.Server.server((page - 1) * limit, limit).then((response) => {
            if (response.status === 200) {
                setServers(response.data);
                return;
            }

            throw new Error(`${response}`);
        }).catch((error: unknown) => {
            if (error instanceof AxiosError && error.code === "ERR_BAD_REQUEST") {
                if (error.status === 401) {
                    user_store.refresh().then(() => setGlobalError(null));
                }

                setGlobalError("Основной сервер не отвечает...");
                return;
            }

            console.log(error);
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
            MainRender={ MainRender }
            currentPageLength={ servers === undefined ? 0 : servers.length }
            letEffectFunction={ letEffectFunction }
        />
    );
}
