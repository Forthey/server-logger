import { useEffect, useState } from "react";

import ServerSystem from "./ServerSystem/ServerSystem";
import { Server } from "../../../models/response/MainResponse";
import FolderSystem from "./FolderSystem/FolderSystem";
import "./Main.css";


export default function Main() {
    const [selected, setSelected] = useState<Server | null>(null);

    return (
        <div id="main">
            { selected === null ?
                <ServerSystem setSelected={setSelected}/>
            :
                <FolderSystem selectedServer={selected} setSelected={setSelected}/>
            }
        </div>
    );
}
