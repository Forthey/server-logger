import { ChangeEvent, useRef, useState } from "react";

import { Directory } from "../../../../../models/response/MainResponse";
import MainService from "../../../../../services/MainService";
import Arrow from "../../../../icons/Arrow";
import "./FoldersComponent.css";


interface Prop {
    serverId:       number
    folders:        Directory[]

    setFolders:     (folders: Directory[]) => void
    setSelected:    (server: null) => void
}


export default function FolderComponent({ folders, serverId, setFolders, setSelected }: Prop) {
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
        ).then((response) => {
            setFolders(response.data);
        })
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
            { folders.length }
        </div>
        </>
    );
}
