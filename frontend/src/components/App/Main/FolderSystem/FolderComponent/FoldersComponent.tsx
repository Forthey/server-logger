import { ChangeEvent, useState } from "react";

import { Directory } from "../../../../../models/response/MainResponse";
import MainService from "../../../../../services/MainService";
import Arrow from "../../../../icons/Arrow";
import "./FoldersComponent.css";



function FolderComponent({ folder }: { folder: Directory }) {
    const date = new Date(folder.created_at);

    return (
        <div className="folder custom-scrollbar">
            <p>{ folder.path }</p>
            <p>{ date.toLocaleTimeString() } | { date.toLocaleDateString() }</p>
        </div>
    );
}


interface Prop {
    serverId:       number
    folders:        Directory[]

    setFolders:     (folders: Directory[]) => void
    setSelected:    (server: null) => void
}


export default function FoldersComponent({ folders, serverId, setSelected }: Prop) {
    const [addError, setAddError]       = useState<string | null>(null);
    const [inputValue, setInputValue]   = useState<string>("");

    function handleInput(event: ChangeEvent<HTMLInputElement>) {
        const value = event.target.value;

        if (value.includes(' ')) {
            return;
        }

        setInputValue(value);
    }

    function postNewDir() {
        MainService.Directory.post_directory(
            [{ path: inputValue, server_id: serverId }, ]
        ).then(() => {
            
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
                <button onClick={postNewDir}>
                    Add
                </button>
            </div>
        </header>
        <div id="add-path-error">
            { addError || "" }
        </div>
        <div id="content">
            { folders.map((folder) => <FolderComponent key={folder.id} folder={folder}/>) }
        </div>
        </>
    );
}
