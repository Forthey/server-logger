import { useState } from "react";

import { Directory, Server } from "../../../../models/response/MainResponse";
import MainService from "../../../../services/MainService";
import SadEmoji from "../../../icons/SadEmoji";
import FoldersComponent from "./FolderComponent/FoldersComponent";
import Menu from "../Menu/Menu";
import "./FolderSystem.css";


interface Prop {
    selectedServer: Server

    setSelected: (server: null) => void
}


export default function FolderSystem({ selectedServer, setSelected }: Prop) {
    const [globalError, setGlobalError] = useState<string | null>(null);
    const [folders, setFolders]         = useState<Directory[]>([]);

    function letEffectFunction(page: number, limit: number) {
        MainService.Directory.get_directory(selectedServer.id, (page - 1) * limit, limit).then((response) => {
            if (response.status === 200) {
                setFolders(response.data as Directory[]);
                return;
            }
        }).catch((error: unknown) => {
            console.log(error);
            setGlobalError("Неизвестная ошибка...");
        });
    }

    const limit = 5;

    const MainRender = (
        <div id="folder-system">
            { globalError === null ?
                <FoldersComponent
                    serverId={ selectedServer.id }
                    folders={ folders }
                    limit={ limit }
                    setGlobalError={ setGlobalError }
                    setFolders={ setFolders }
                    setSelected={ setSelected }
                />
            :
                <div id="folder-system-error">
                    <p id="p-error">Ошибка: { globalError }</p>
                    <SadEmoji/>
                </div>
            }
        </div>
    );
    
    return (
        <Menu
            limit={ limit }
            MainRender={ MainRender }
            currentPageLength={ folders.length }
            letEffectFunction={ letEffectFunction }
        />
    );
}
