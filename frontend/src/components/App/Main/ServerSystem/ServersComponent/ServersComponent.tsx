import { Server } from "../../../../../models/response/MainResponse"
import ServerIcon from "../../../../icons/ServerIcon";
import Terminal from "../../../../icons/Terminal";
import "./ServersComponent.css";


interface ServerProp {
    server: Server

    setSelected: (server: Server) => void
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
    servers: Server[] | undefined
    
    setSelected: (server: Server) => void
} 


export default function ServersComponent({ servers, setSelected }: ServersComponentProp) {
    if (servers === undefined) {
        return <></>;
    }

    return (
        <div id="servers-component">
            <h2>Список агентов: </h2>

            { servers.length === 0 ?
                <p>Ой... Нет информации о доступных серверах...</p>
            :
                <div id="server-container" className="custom-scrollbar">
                    { servers.map((server) => <ServerComponent key={server.id} server={server} setSelected={setSelected}/> ) }
                </div>
            }
        </div>
    );
}
