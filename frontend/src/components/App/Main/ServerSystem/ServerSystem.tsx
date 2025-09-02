import { useState } from "react";

import { Server } from "../../../../models/response/MainResponse";
import MainService from "../../../../services/MainService";
import SadEmoji from "../../../icons/SadEmoji";
import ServersComponent from "./ServersComponent/ServersComponent";
import Menu from "../Menu/Menu";
import "./ServerSystem.css";


interface Prop {
    setSelected: (server: Server) => void
}


export default function ServerSystem({ setSelected }: Prop) {
    const [globalError, setGlobalError] = useState<string | null>(null);
    const [servers, setServers]         = useState<Server[] | null>(null);

    function letEffectFunction(page: number, limit: number) {
        MainService.Server.server((page - 1) * limit, limit).then((response) => {
            setServers(response.data);
            return;
        }).catch((error: unknown) => {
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
            limit={ 10 }
            MainRender={ MainRender }
            currentPageLength={ servers === null ? 0 : servers.length }
            letEffectFunction={ letEffectFunction }
        />
    );
}
