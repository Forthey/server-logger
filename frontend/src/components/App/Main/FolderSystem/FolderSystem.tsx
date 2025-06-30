import { useContext, useState } from "react";

import { AxiosError } from "axios";

import { Directory, Server } from "../../../../models/response/MainResponse";
import MainService from "../../../../services/MainService";
import SadEmoji from "../../../icons/SadEmoji";
import FolderComponent from "./FolderComponent/FoldersComponent";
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
        MainService.Directory.get_directory(0, (page - 1) * limit, limit).then((response) => {
            if (response.status === 200) {
                setFolders(response.data);
                return;
            }

            throw new Error(`${response}`);
        }).catch((error: unknown) => {
            if (error instanceof AxiosError && error.code === "ERR_BAD_REQUEST") {
                if (error.status === 401) {
                    user_store.refresh();
                }
                
                setGlobalError("Основной сервер не отвечает...");
                return;
            }

            console.log(error);
            setGlobalError("Неизвестная ошибка...")
        });
    }

    const MainRender = (
        <>
        { globalError === null ?
            <FolderComponent folders={folders} setSelected={setSelected}/>
        :
            <>
            <p id="p-error">Ошибка: { globalError }</p>
            <SadEmoji/>
            </>
        }
        </>
    );
    
    return (
        <Menu
            MainRender={MainRender}
            currentPageLength={folders.length}
            letEffectFunction={letEffectFunction}
        />
    );
}
