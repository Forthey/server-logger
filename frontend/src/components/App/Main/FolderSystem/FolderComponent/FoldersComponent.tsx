import { useState } from "react";

import { Directory } from "../../../../../models/response/MainResponse";
import Arrow from "../../../../icons/Arrow";
import "./FoldersComponent.css";


interface Prop {
    folders: Directory[]

    setSelected: (server: null) => void
}


export default function FolderComponent({ folders, setSelected }: Prop) {
    const [addError, setAddError]   = useState<string | null>(null);
    
    return (
        <>
        <header>
            <button onClick={ () => setSelected(null) }>
                <Arrow/>
            </button>
            <div id="add-folder">
                <input/>
                <button>
                    Add
                </button>
            </div>
        </header>
        <div id="add-path-error">
            { addError || "" }
        </div>
        <div id="content">
            
        </div>
        </>
    );
}
