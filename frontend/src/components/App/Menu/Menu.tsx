import { useEffect, useState } from "react";

import { AxiosError } from "axios";

import ServerIcon from "../../icons/Server";
import Terminal from "../../icons/Terminal";
import { Server } from "../../../models/response/MainResponse";
import MainService from "../../../services/MainService";
import "./Menu.css";
import SadEmoji from "../../icons/SadEmoji";


interface ServerProp {
    server: Server
}


function ServerComponent({ server }: ServerProp) {
    function ipToRGBA(ip: number[]): string {
        let result = "";

        for (let index = 0; index <= 2; index += 1) {
            result += `${(ip[index] + ip[3]) / 5}, `
        }

        result += "1";

        return result;
    }

    const rgba: string = ipToRGBA(server.ip_address.split(".").map((value) => parseInt(value)));

    return (
        <div className="server-info" style={ { borderColor: `rgba(${rgba})` } }>
            <ServerIcon/>
            <p className="server-ip">ip: { server.ip_address }</p>
            <div style={ { backgroundColor: server.is_active ? "#388b4d" : "#b13535" } }></div>
            <p>добавлен: { server.created_at.toLocaleTimeString() } | { server.created_at.toLocaleDateString() }</p>
            <Terminal className={ server.is_active ? "" : "icon-disabled" }/>
        </div>
    );
}


interface ServersComponentProp {
    servers: Array<Server>
} 


function ServersComponent({ servers }: ServersComponentProp) {
    return (
        <>
        <h2>Список агентов: </h2>

        { servers.length === 0 ?
            <p>Ой... Нет информации о доступных серверах...</p>
        :
            <div id="server-container">
                { servers.map((server) => <ServerComponent server={server}/> ) }
            </div>
        }
        </>
    );
}


export default function Menu() {
    const [isLoading, setLoading]       = useState<boolean>(true);
    const [globalError, setGlobalError] = useState<string | null>(null);
    const [servers, setServers]         = useState<Array<Server>>(new Array());

    useEffect(() => {
        MainService.Server.server(0, 20).then((response) => {
            if (response.status === 200) {
                setServers(response.data);
                return;
            }

            throw new Error(`${response}`);
        }).catch((error: unknown) => {
            if (error instanceof AxiosError && error.code === "ERR_BAD_REQUEST") {
                console.log(error);
                setGlobalError("Основной сервер не отвечает...");
                return;
            }

            console.log(error);
            setGlobalError("Неизвестная ошибка...")
        });
        
        setLoading(false);
    }, []);

    return (
        <div id="menu">
            { globalError === null ?
                <ServersComponent servers={servers}/>
            :
                <>
                <p>Ошибка: { globalError }</p>
                <SadEmoji/>
                </>
            }
        </div>
    );
}
