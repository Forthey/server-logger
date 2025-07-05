import { ChangeEvent, useContext, useEffect, useState, KeyboardEvent, useRef } from "react";

import { AxiosError } from "axios";

import { Directory, TrackingData, TrackingPatchData } from "../../../../../models/response/MainResponse";
import MainService from "../../../../../services/MainService";
import Arrow from "../../../../icons/Arrow";
import { context } from "../../../../..";
import "./FoldersComponent.css";



interface FolderComponentProp {
    folder: Directory
}


function FolderComponent({ folder }: FolderComponentProp) {
    const [settings, setSettings]    = useState<TrackingData | null>(null);
    const [isAdding, setAdding]     = useState<boolean | null>(null);

    const newKeyword = useRef<HTMLInputElement>(null);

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

    function handleKeyDown(event: KeyboardEvent<HTMLInputElement>) {
        if (event.key !== "Enter" || newKeyword.current === null) {
            return;
        }

        function addNewKeyword(newSettings: TrackingPatchData) {
            MainService.Directory.patch_tracking_directory(folder.id, newSettings)
            .then(() => {
                setSettings({
                    directory_id: folder.id,
                    ...newSettings
                } as TrackingData);

                setAdding(false);
            }).catch((error) => {
                console.log("Add new keyword error:");
                console.log(error);
            });
        }

        function addToSettings(localSettings: TrackingData) {
            if (newKeyword.current === null) {
                console.log("Just... How?...");

                return;
            }

            localSettings.keywords.push(newKeyword.current.value);

            addNewKeyword(localSettings);
        }

        if (settings === null) {
            const newSettings = {
                directory_id: folder.id,
                keywords: [],
                file_extensions: []
            } as TrackingData;

            MainService.Directory.track_directory(newSettings)
            .then(() => {
                addToSettings(newSettings);
            });
        } else {
            addToSettings(settings);
        }
    }

    function removeKeyword(index: number) {
        if (settings === null) {
            return;
        }

        settings.keywords.splice(index, 1);

        MainService.Directory.patch_tracking_directory(folder.id, settings)
        .then(() => {
            setSettings({
                directory_id: folder.id,
                keywords: settings.keywords,
                file_extensions: settings.file_extensions
            } as TrackingData);
        })
        .catch((exception) => {
            console.log(exception);
        });
    }

    return (
        <div className="folder">
            <div>
                <p>{">"} { folder.path }</p>
                
                <div>
                    <p>создан: { date.toLocaleTimeString() } { date.toLocaleDateString() }</p>
                </div>
            </div>

            <div className="keywords">
                { settings !== null && 
                    settings.keywords.map(
                            (keyword, index) =>
                            <div className="keyword" key={index}>
                                <p>{ keyword }</p>
                                <button onClick={() => { removeKeyword(index) }}>x</button>
                            </div>
                        )
                }

                <div className="add-btn" onClick={ () => {
                    if (isAdding) {
                        return;
                    }

                    setAdding(true);
                } }>
                { isAdding ?
                    <input
                        onBlur={ () => setAdding(false) }
                        autoFocus={ true }
                        onKeyDown={ (event) => handleKeyDown(event) }
                        ref={ newKeyword }
                    />
                :
                    <>+</>
                }
                </div>
            </div>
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
