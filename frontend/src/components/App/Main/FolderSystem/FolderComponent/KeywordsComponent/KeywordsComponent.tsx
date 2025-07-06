import { useState, KeyboardEvent, useRef } from "react";

import { Directory, TrackingData, TrackingPatchData } from "../../../../../../models/response/MainResponse";
import MainService from "../../../../../../services/MainService";


interface Prop {
    folder:         Directory
    settings:       TrackingData | null

    setSettings:    (value: TrackingData | null) => void
}


function KeywordsComponent({ folder, settings, setSettings }: Prop) {
    const [isAdding, setAdding] = useState<boolean | null>(null);

    const newKeyword = useRef<HTMLInputElement>(null);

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
            console.log("Remove keyword error:");
            console.log(exception);
        });
    }

    return (
        <>
        <p>Ключевые слова:</p>
        <div className="additional">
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
        </>
    );
}


export default KeywordsComponent;
