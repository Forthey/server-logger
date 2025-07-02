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

    function letEffectFunction(page: number, limit: number, retry: boolean = false) {
        MainService.Directory.get_directory(selectedServer.id, (page - 1) * limit, limit).then((response) => {
            if (response.status === 200) {
                setFolders(response.data as Directory[]);
                return;
            }

            throw new Error(`${response}`);
        }).catch((error: unknown) => {
            if (error instanceof AxiosError) {
                if (error.status === 401) {
                    if (retry) {
                        setGlobalError("Неизвестная ошибка с авторизацией...");
                        return;
                    }

                    user_store.refresh().then(() => {
                        letEffectFunction(page, limit, true);
                    });

                    return;
                }

                setGlobalError("Основной сервер не отвечает...");
                return;
            }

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
