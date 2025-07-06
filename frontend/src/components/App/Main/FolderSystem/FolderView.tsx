import { useState } from "react";

import FolderViewComponent from "./FolderViewComponent/FolderViewComponent";
import { Directory } from "../../../../models/response/MainResponse";
import { Event } from "../../../../models/response/MainResponse";
import MainService from "../../../../services/MainService";
import Arrow from "../../../icons/Arrow";
import Menu from "../Menu/Menu";
import "./FolderView.css";


interface Prop {
    selectedDir:    Directory

    setSelectedDir: (value: null)   => void
    setGlobalError: (value: string) => void
}


function FolderView({ selectedDir, setSelectedDir, setGlobalError }: Prop) {
    const [logs, setLogs]   = useState<Event[] | null>(null);

    function letEffectFunction(page: number, limit: number) {
        MainService.Directory.get_directory_events(selectedDir.id, (page - 1) * limit, limit).then((response) => {
            setLogs(response.data);
        }).catch((error: unknown) => {
            console.log(error);
            setGlobalError("Неизвестная ошибка логов...");
            setSelectedDir(null);
        });
    }

    const MainRender = (
        <div id="folder-view">
            <button onClick={ () => setSelectedDir(null) }>
                <Arrow/>
            </button>

            { logs?.length === 0 &&
                <div id="folder-view-nothing">
                    Ничего нет...
                </div>
            }

            <div id="content" className="custom-scrollbar">
                {
                    logs?.map((log) => 
                        <FolderViewComponent log={log}/>
                    )
                }
            </div>
        </div>
    );

    const limit = 10;
    
    return (
        <div id="selected-dir" style={ { visibility: selectedDir === null ? "hidden" : "visible" } }>
            <Menu
                limit={ limit }
                MainRender={ MainRender }
                currentPageLength={ logs === null ? 0 : logs.length }
                letEffectFunction={ letEffectFunction }
            />
        </div>
    );
}


export default FolderView;
