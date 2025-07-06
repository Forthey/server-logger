import { useState } from "react";

import { Directory, Server } from "../../../../models/response/MainResponse";
import FoldersComponent from "./FolderComponent/FoldersComponent";
import MainService from "../../../../services/MainService";
import SadEmoji from "../../../icons/SadEmoji";
import FolderView from "./FolderView";
import Menu from "../Menu/Menu";
import "./FolderSystem.css";


interface Prop {
    selectedServer: Server

    setSelectedServer: (server: null) => void
}


export default function FolderSystem({ selectedServer, setSelectedServer }: Prop) {
    const [globalError, setGlobalError] = useState<string | null>(null);
    const [folders, setFolders]         = useState<Directory[]>([]);
    const [selectedDir, setSelectedDir] = useState<Directory | null>(null);

    function letEffectFunction(page: number, limit: number) {
        MainService.Directory.get_directory(selectedServer.id, (page - 1) * limit, limit).then((response) => {
            setFolders(response.data as Directory[]);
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
                    setSelected={ setSelectedServer }
                    setSelectedDir={ setSelectedDir }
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
        <>
        { selectedDir !== null ?
            <FolderView
                selectedDir={ selectedDir }
                setSelectedDir={ setSelectedDir }
                setGlobalError={ setGlobalError }
            />
        :
            <Menu
                limit={ limit }
                MainRender={ MainRender }
                currentPageLength={ folders.length }
                letEffectFunction={ letEffectFunction }
            />
        }
        </>
    );
}
