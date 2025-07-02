import { ChangeEvent, useContext, useEffect, useState, KeyboardEvent } from "react";

import { AxiosError } from "axios";

import { Directory, TrackingData } from "../../../../../models/response/MainResponse";
import MainService from "../../../../../services/MainService";
import Arrow from "../../../../icons/Arrow";
import { context } from "../../../../..";
import "./FoldersComponent.css";



interface FolderComponentProp {
    folder: Directory

    setGlobalError: (value: string) => void

}


function FolderComponent({ folder, setGlobalError }: FolderComponentProp) {
    const { user_store } = useContext(context);

    const [setting, setSettings]    = useState<TrackingData | null>(null);
    const [isAdding, setAdding]     = useState<boolean | null>(null);

    function letEffectFunction(retry: boolean = false) {
        MainService.Directory.get_tracking_directory(folder.id)
        .then((response) => {
            setSettings(response.data);    
        })
        .catch((exception) => {
            if (exception instanceof AxiosError) {
                if (exception.status === 404) {
                    return;
                }

                if (exception.status === 401) {
                    if (retry) {
                        setGlobalError("Неизвестная ошибка с авторизацией...");
                        return;
                    }

                    user_store.refresh().then(() => {
                        letEffectFunction(true);
                    });

                    return;
                }
            }
        });
    }

    useEffect(() => {
        letEffectFunction();
    }, []);

    const date = new Date(folder.created_at);

    function handleKeyDown(event: KeyboardEvent<HTMLInputElement>) {
        if (event.key !== "Enter") {
            return;
        }

        setAdding(false);
    }

    return (
        <div className="folder custom-scrollbar">
            <div>
                <p>{">"} { folder.path }</p>
                <p>{ date.toLocaleTimeString() } | { date.toLocaleDateString() }</p>
            </div>

            { setting !== null &&
                <div className="keywords">
                    {
                        setting.keywords.map(
                            (keyword, index) =>
                            <div>
                                <p key={index}>{ keyword }</p>
                                <button>x</button>
                            </div>
                        ) 
                    }

                    <div>
                        { isAdding ?
                            <input
                                onBlur={ () => setAdding(false) }
                                autoFocus={ true }
                                onKeyDown={ (event) => handleKeyDown(event) }
                            />
                        :
                            <button onClick={ () => setAdding(true) }>
                                +
                            </button>
                        }
                    </div>
                </div>
            }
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
    const { user_store } = useContext(context);
    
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

    function postNewDir(retry: boolean = false) {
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
                if (error.status === 401) {
                    if (retry) {
                        setGlobalError("Неизвестная ошибка с авторизацией...");
                        return;
                    }

                    user_store.refresh().then(() => {
                        postNewDir(true);
                    });

                    return;
                } else if (error.status === 400) {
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
                    setGlobalError={ setGlobalError }
                />) 
            }
        </div>
        </>
    );
}
