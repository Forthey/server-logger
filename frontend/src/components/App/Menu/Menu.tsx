import { useEffect, useState } from "react";

import ServerIcon from "../../icons/Server";
import Terminal from "../../icons/Terminal";
import "./Menu.css";
import { randInt } from "three/src/math/MathUtils";


interface Server {
    ip:         string
    status:     boolean
    added_at:   Date
    updated_at: Date
}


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

    const rgba: string = ipToRGBA(server.ip.split(".").map((value) => parseInt(value)));

    return (
        <div className="server-info" style={ { background: `linear-gradient(90deg, rgba(24, 23, 29, 1) 0%, rgba(${rgba}) 100%)` } }>
            <ServerIcon/>
            <p className="server-ip">ip: { server.ip }</p>
            <div style={ { backgroundColor: server.status ? "#388b4d" : "#b13535" } }></div>
            <p>добавлен: { server.added_at.toLocaleTimeString() } | { server.added_at.toLocaleDateString() }</p>
            <p>обновлен: { server.updated_at.toLocaleTimeString() } | { server.updated_at.toLocaleDateString() }</p>
            <Terminal className={ server.status ? "" : "icon-disabled" }/>
        </div>
    );
}


export default function Menu() {
    const [servers, setServers] = useState<Array<Server>>(new Array());

    useEffect(() => {
        // Только для визуальных тестов:

        for (let i = 0; i < 20; i += 1) {
            servers.push({ ip: `${randInt(0, 255)}.${randInt(0, 255)}.${randInt(0, 255)}.${randInt(0, 255)}`, status: true, added_at: new Date(Date.now()), updated_at: new Date(Date.now()) });
        }
        
        setServers(servers);
    });

    return (
        <div id="menu">
            <h2>Список агентов: </h2>
            { servers.length === 0 ?
                <p>Ой... Нет информации о доступных серверах...</p>
            :
                <div id="server-container">
                    { servers.map((server) => <ServerComponent server={server}/> ) }
                </div>
            }
        </div>
    );
}
