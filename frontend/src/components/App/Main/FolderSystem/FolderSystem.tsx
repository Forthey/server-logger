import { useContext, useState } from "react";

import { AxiosError } from "axios";

import { Directory, Server } from "../../../../models/response/MainResponse";
import MainService from "../../../../services/MainService";
import SadEmoji from "../../../icons/SadEmoji";
import FoldersComponent from "./FolderComponent/FoldersComponent";
import Menu from "../Menu/Menu";
import { context } from "../../../..";
import "./FolderSystem.css";


interface Prop {
    selectedServer: Server

    setSelected: (server: null) => void
}


export default function FolderSystem({ selectedServer, setSelected }: Prop) {
    const { user_store } = useContext(context);
    
    const [globalError, setGlobalError] = useState<string | null>(null);
    const [folders, setFolders] = useState<Directory[]>([]);

    function letEffectFunction(page: number, limit: number) {
        MainService.Directory.get_directory(selectedServer.id, (page - 1) * limit, limit).then((response) => {
            if (response.status === 200) {
                setFolders(response.data as Directory[]);
                return;
            }

            throw new Error(`${response}`);
        }).catch((error: unknown) => {
            if (error instanceof AxiosError && error.code === "ERR_BAD_REQUEST") {
                if (error.status === 401) {
                    throw new Error(`${error.status}`);
                }
                
                setGlobalError("Основной сервер не отвечает...");
                return;
            }

            console.log(error);
            setGlobalError("Неизвестная ошибка...")
        });
    }

    const MainRender = (
        <div id="folder-system">
            { globalError === null ?
                <FoldersComponent
                    serverId={selectedServer.id}
                    folders={folders}
                    setFolders={setFolders}
                    setSelected={setSelected}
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
            MainRender={MainRender}
            currentPageLength={folders.length}
            letEffectFunction={letEffectFunction}
        />
    );
}
