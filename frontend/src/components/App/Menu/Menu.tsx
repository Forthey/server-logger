import { useEffect, useState } from "react";

import { AxiosError } from "axios";

import ServerIcon from "../../Icons/Server";
import Terminal from "../../Icons/Terminal";
import SadEmoji from "../../Icons/SadEmoji";
import Play from "../../Icons/Play";
import { Server } from "../../../models/response/MainResponse";
import MainService from "../../../services/MainService";
import "./Menu.css";


interface ServerProp {
    server: Server
}


function ServerComponent({ server }: ServerProp) {
    const date = new Date(server.created_at);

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
            <p>{ date.toLocaleDateString() } | { date.toLocaleTimeString() }</p>
            <Terminal className={ server.is_active ? "" : "icon-disabled" }/>
        </div>
    );
}


interface ServersComponentProp {
    servers: Server[]
} 


function ServersComponent({ servers }: ServersComponentProp) {
    // TODO: добавить key для ServerComponent, как Никита начнет присылать id сервера в бд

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


interface SelectMenuProp {
    globalError:    string | null
    servers:        Server[]
    limit:          number
    page:           number
    
    setPage:        (page: number) => void
}


function SelectMenu({ globalError, servers, limit, page, setPage }: SelectMenuProp) {
    return (
        <>
        { globalError === null ?
            <ServersComponent servers={servers}/>
        :
            <>
            <p>Ошибка: { globalError }</p>
            <SadEmoji/>
            </>
        }
        
        <footer>
            <button disabled={ page === 1 } onClick={ () => { setPage(page === 1 ? page : page - 1) } }><Play/></button>
            <p>{ page }</p>
            <button disabled={ servers.length !== limit } onClick={ () => { setPage(servers.length === limit ? page + 1 : page) } }><Play/></button>
        </footer>
        </>
    );
}


export default function Menu() {
    const [isLoading, setLoading]       = useState<boolean>(true);
    const [globalError, setGlobalError] = useState<string | null>(null);
    const [selectedServer, setSelected] = useState<Server | null>(null);
    const [servers, setServers]         = useState<Server[]>([]);
    const [page, setPage]               = useState<number>(1);

    const limit = 10;

    useEffect(() => {
        MainService.Server.server((page - 1) * limit, limit).then((response) => {
            if (response.status === 200) {
                setServers(response.data);
                return;
            }

            throw new Error(`${response}`);
        }).catch((error: unknown) => {
            if (error instanceof AxiosError && error.code === "ERR_BAD_REQUEST") {
                setGlobalError("Основной сервер не отвечает...");
                return;
            }

            console.log(error);
            setGlobalError("Неизвестная ошибка...")
        });
        
        setLoading(false);
    }, [page, ]);

    return (
        <div id="menu">
            <SelectMenu
                globalError={ globalError }
                servers={ servers }
                limit={ limit }
                page={ page }
                setPage={ setPage }/>
        </div>
    );
}
