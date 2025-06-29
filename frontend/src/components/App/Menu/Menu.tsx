import { useEffect, useState } from "react";

import { AxiosError } from "axios";

import ServerIcon from "../../icons/ServerIcon";
import Terminal from "../../icons/Terminal";
import SadEmoji from "../../icons/SadEmoji";
import Play from "../../icons/Play";
import { Server } from "../../../models/response/MainResponse";
import MainService from "../../../services/MainService";
import "../../Animation/Animation.css";
import "./Menu.css";


interface ServerProp {
    server: Server

    setSelected: (server: Server | null) => void
}


function ServerComponent({ server, setSelected }: ServerProp) {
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
            <Terminal onClick={() => { setSelected(server) }} className={ server.is_active ? "" : "icon-disabled" }/>
        </div>
    );
}


interface ServersComponentProp {
    servers: Server[]
    
    setSelected: (server: Server | null) => void
} 


function ServersComponent({ servers, setSelected }: ServersComponentProp) {
    // TODO: добавить key для ServerComponent, как Никита начнет присылать id сервера в бд

    return (
        <>
        <h2>Список агентов: </h2>

        { servers.length === 0 ?
            <p>Ой... Нет информации о доступных серверах...</p>
        :
            <div id="server-container">
                { servers.map((server) => <ServerComponent server={server} setSelected={setSelected}/> ) }
            </div>
        }
        </>
    );
}


interface SelectMenuProp {
    globalError:    string | null
    servers:        Server[]
    isLoading:      boolean
    limit:          number
    page:           number
    
    setLoading:     (isLoading: boolean) => void
    setPage:        (page: number) => void,
    setSelected:    (server: Server | null) => void
}


function SelectMenu({ globalError, servers, limit, page, isLoading, setLoading, setPage, setSelected }: SelectMenuProp) {
    return (
        <>
        { isLoading &&
            <div className="loading">
                <div className="loader"></div>
            </div>
        }

        <div id="menu-content" className={ isLoading ? "blur" : "" }>
            { globalError === null ?
            <ServersComponent servers={servers} setSelected={setSelected}/>
            :
                <>
                <p id="p-error">Ошибка: { globalError }</p>
                <SadEmoji/>
                </>
            }
            
            <footer>
                <button disabled={ page === 1 } onClick={ () => { 
                        setPage(page === 1 ? page : page - 1);
                        setLoading(true); 
                    } }><Play/></button>
                <p>{ page }</p>
                <button disabled={ servers.length !== limit } onClick={ () => { 
                        setPage(servers.length === limit ? page + 1 : page);
                        setLoading(true);
                     } }><Play/></button>
            </footer>
        </div>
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
            { selectedServer === null ?
                <SelectMenu
                    globalError={ globalError }
                    servers={ servers }
                    limit={ limit }
                    page={ page }
                    isLoading={ isLoading }
                    setLoading={ setLoading }
                    setPage={ setPage }
                    setSelected={ setSelected }
                />
            :
                <></>
            }
            
        </div>
    );
}
