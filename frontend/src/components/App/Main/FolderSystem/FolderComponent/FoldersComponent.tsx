import { ChangeEvent, useEffect, useState } from "react";

import { AxiosError } from "axios";

import { Directory, TrackingData } from "../../../../../models/response/MainResponse";
import ExtensionsComponent from "./ExtensionsComponent/ExtensionsComponent";
import KeywordsComponent from "./KeywordsComponent/KeywordsComponent";
import MainService from "../../../../../services/MainService";
import Arrow from "../../../../icons/Arrow";
import "./FoldersComponent.css";


interface FolderComponentProp {
    folder: Directory
}


function FolderComponent({ folder }: FolderComponentProp) {
    const [settings, setSettings]    = useState<TrackingData | null>(null);

    useEffect(() => {
        MainService.Directory.get_tracking_directory(folder.id)
        .then((response) => {
            setSettings(response.data);    
        })
        .catch((exception) => {
            if (exception instanceof AxiosError) {
                if (exception.status === 404) {
                    return;
                }
            }
        });
    }, [folder.id, ]);

    const date = new Date(folder.created_at);

    return (
        <div className="folder">
            <div>
                <p>{">"} { folder.path }</p>
                
                <div>
                    <p>создан: { date.toLocaleTimeString() } { date.toLocaleDateString() }</p>
                </div>
            </div>
            <KeywordsComponent
                folder={ folder }
                settings={ settings }
                
                setSettings={ setSettings }
            />
            <ExtensionsComponent
                folder={ folder }
                settings={ settings }
                
                setSettings={ setSettings }
            />
        </div>
    );
}


interface Prop {
    serverId:       number
    limit:          number
    folders:        Directory[]

    setGlobalError: (value: string) => void
    setFolders:     (folders: Directory[]) => void
    setSelected:    (server: null) => void
}


export default function FoldersComponent({ folders, limit, serverId, setGlobalError, setFolders, setSelected }: Prop) {
    const [addError, setAddError]       = useState<string | null>(null);
    const [inputValue, setInputValue]   = useState<string>("");

    function handleInput(event: ChangeEvent<HTMLInputElement>) {
        const value = event.target.value;

        if (value.includes(' ')) {
            return;
        }

        if (addError !== null) {
            setAddError(null);
        }

        setInputValue(value);
    }

    function postNewDir() {
        setInputValue("");

        if (addError !== null) {
            setAddError(null);
        }

        MainService.Directory.post_directory(
            { path: inputValue, server_id: serverId }
        ).then((response) => {
            if (folders.length === limit) {
                return;
            }

            setFolders([response.data, ...folders]);
        }).catch((error) => {
            if (error instanceof AxiosError) {
                if (error.status === 422) {
                    setAddError("Директория уже просматривается");
                    return;
                }

                setGlobalError("Основной сервер не отвечает...");
                return;
            }

            console.log(error);
            setGlobalError("Неизвестная ошибка...");
        });
    }
    
    return (
        <>
        <header>
            <button onClick={ () => setSelected(null) }>
                <Arrow/>
            </button>
            <div id="add-folder">
                <input value={inputValue} onInput={handleInput}/>
                <button onClick={() => postNewDir()}>
                    Add
                </button>
            </div>
        </header>
        <div id="add-path-error">
            { addError || "" }
        </div>
        <h2 id="h2-title">Список обозреваемых директорий:</h2>
        <div id="content" className="custom-scrollbar">
            {
                folders.map((folder) =>
                <FolderComponent
                    key={ folder.id }
                    folder={ folder }
                />) 
            }
        </div>
        </>
    );
}
