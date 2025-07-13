import { ChangeEvent, useEffect, useState, useContext } from "react";

import { AxiosError } from "axios";

import { Directory, TrackingData } from "../../../../../models/response/MainResponse";
import MainService from "../../../../../services/MainService";
import AttributeComponent from "./AttributeComponent";
import { DeleteData } from "../FolderSystem";
import Arrow from "../../../../icons/Arrow";
import { context } from "../../../../..";
import "./FoldersComponent.css";


interface FolderComponentProp {
    folder: Directory

    setSelectedDir: (dir: Directory)    =>  void
    setAcceptDel:   (dir: DeleteData)    =>  void
}


function FolderComponent({ folder, setSelectedDir, setAcceptDel }: FolderComponentProp) {
    const [settings, setSettings]   = useState<TrackingData | null>(null);
    const [isLoading, setLoading]   = useState<boolean>(true);

    const { user_store } = useContext(context);

    useEffect(() => {
        if (!isLoading) {
            return;
        }

        MainService.Directory.get_tracking_directory(folder.id)
        .then((response) => {
            setSettings(response.data);    
        })
        .catch((exception) => {
            if (exception instanceof AxiosError) {
                if (exception.status === 404) {
                    setSettings(null);
                    return;
                }
            }
        }).finally(() => {
            setLoading(false);
        });
    }, [folder.id, isLoading, ]);

    const date = new Date(folder.created_at);

    let status: string = "";

    switch (folder.status) {
        default:
        case 0:
            status = "unknown";
            break;
        case 1:
            status = "missing";
            break
        case 2:
            status = "available";
            break
    }

    return (
        <div className={`folder ${status}`}> 
            { (user_store.get_user().is_superuser || settings !== null) &&
                <button onClick={
                    () => {
                        let deleteData: DeleteData;

                        if (settings !== null) {
                            deleteData = { directory: folder, afterDelete: () => setLoading(true), isFullDelete: false };
                        } else {
                            deleteData = { directory: folder, afterDelete: () => { }, isFullDelete: true };
                        }

                        setAcceptDel(deleteData);
                    }
                }>X</button>
            }
            <div className="loading" style={ { visibility: isLoading ? "visible" : "hidden" } }>
                <div className="loader"></div>
            </div>
            <div className={isLoading ? "blur" : ""}>
                <div onClick={ () => setSelectedDir(folder) }>
                    <p>{">"} { folder.path }</p>
                    
                    <div>
                        <p>создан: { date.toLocaleTimeString() } { date.toLocaleDateString() }</p>
                    </div>
                </div>
                <AttributeComponent
                    attribute="keywords"
                    folder={ folder }
                    settings={ settings }
                    
                    setLoading={ setLoading }
                    setSettings={ setSettings }
                />

                <AttributeComponent
                    attribute="file_extensions"
                    folder={ folder }
                    settings={ settings }
                    
                    setLoading={ setLoading }
                    setSettings={ setSettings }
                />
            </div>
        </div>
    );
}


interface Prop {
    serverId:       number
    limit:          number
    folders:        Directory[]

    setGlobalError: (value:     string)         =>  void
    setFolders:     (folders:   Directory[])    =>  void
    setSelected:    (server:    null)           =>  void
    setSelectedDir: (dir:       Directory)      =>  void
    setAcceptDel:   (dir:       DeleteData)      =>  void
}


export default function FoldersComponent(
    { folders, limit, serverId, setGlobalError, setFolders, setSelectedDir, setSelected, setAcceptDel }: Prop
) {
    const [addError, setAddError]       = useState<string | null>(null);
    const [isAddLoading, setAddLoading] = useState<boolean>(false);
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

        setAddLoading(true);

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
        }).finally(() => {
            setAddLoading(false);
        });
    }

    return (
        <>
        <header>
            { isAddLoading && 
                <div className="loading">
                    <div className="loader"></div>
                </div> 
            }
            <div style={isAddLoading ? { filter: "blur(2px)" } : {}}>
                <button onClick={ () => setSelected(null) }>
                    <Arrow/>
                </button>
                <div id="add-folder">
                    <input value={inputValue} onInput={handleInput}/>
                    <button onClick={() => postNewDir()}>
                        Add
                    </button>
                </div>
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
                    setSelectedDir={ setSelectedDir }
                    setAcceptDel={ setAcceptDel }
                />) 
            }
        </div>
        </>
    );
}
