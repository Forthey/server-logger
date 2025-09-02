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


export interface DeleteData {
    directory:      Directory
    isFullDelete:   boolean

    afterDelete:    () => void
}


export default function FolderSystem({ selectedServer, setSelectedServer }: Prop) {
    const [globalError, setGlobalError] = useState<string | null>(null);
    const [folders, setFolders]         = useState<Directory[]>([]);
    const [selectedDir, setSelectedDir] = useState<Directory | null>(null);
    const [acceptDelete, setAcceptDel]  = useState<DeleteData | null>(null);

    function letEffectFunction(page: number, limit: number) {
        MainService.Directory.get_directory(selectedServer.id, (page - 1) * limit, limit).then((response) => {
            setFolders(response.data as Directory[]);
        }).catch((error: unknown) => {
            console.log(error);
            setGlobalError("Неизвестная ошибка...");
        });
    }

    function deleteDirectory() {
        if (acceptDelete === null) {
            return;
        }

        console.log(acceptDelete);

        let promise = acceptDelete.isFullDelete ?
            MainService.Directory.delete_directory(acceptDelete.directory.id) :
            MainService.Directory.untrack_directory(acceptDelete.directory.id)

        promise
        .then(() => {
            if (!acceptDelete.isFullDelete) {
                return;
            }

            setFolders(folders.filter((folder) => folder.id !== acceptDelete.directory.id));
        })
        .catch((exception) => {
            console.log(exception);
            setGlobalError("Ошибка при удалении директории...");
        })
        .finally(() => {
            acceptDelete.afterDelete();
            setAcceptDel(null);
        });
    }

    const limit = 5;

    const MainRender = (
        <>
        { acceptDelete &&
            <div id="delete-div">
                <div>
                    <div>
                        <h3>Вы точно хотите удалить директорию?</h3>
                        <p>"{ acceptDelete.directory.path }"</p>
                        <p>Восстановить её логи в базе данных будет <p
                            style={ {color: "#cf6262"} }>НЕВОЗМОЖНО!
                            </p>
                        </p>
                    </div>
                    <div>
                        <button onClick={ deleteDirectory }>УДАЛИТЬ</button>
                        <button onClick={() => { setAcceptDel(null) }}>Отменить</button>
                    </div>
                </div>
            </div>
        }

        <div id="folder-system" className={acceptDelete ? "blur" : ""}>
            { globalError === null ?
                <FoldersComponent
                    serverId={ selectedServer.id }
                    folders={ folders }
                    limit={ limit }
                    setGlobalError={ setGlobalError }
                    setFolders={ setFolders }
                    setSelected={ setSelectedServer }
                    setSelectedDir={ setSelectedDir }
                    setAcceptDel={ setAcceptDel }
                />
            :
                <div id="folder-system-error">
                    <p id="p-error">Ошибка: { globalError }</p>
                    <SadEmoji/>
                </div>
            }
        </div>
        </>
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
