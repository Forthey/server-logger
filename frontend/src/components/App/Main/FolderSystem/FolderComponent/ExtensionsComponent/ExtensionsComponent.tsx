import { useRef, KeyboardEvent, useState } from "react";

import { Directory, TrackingData, TrackingPatchData } from "../../../../../../models/response/MainResponse";
import MainService from "../../../../../../services/MainService";


interface Prop {
    folder:         Directory
    settings:       TrackingData | null

    setSettings:    (value: TrackingData | null) => void
}


function ExtensionsComponent({ folder, settings, setSettings }: Prop) {
    const [isAdding, setAdding] = useState<boolean | null>(null);
    
    const newExtension = useRef<HTMLInputElement>(null);

    function handleKeyDown(event: KeyboardEvent<HTMLInputElement>) {
        if (event.key !== "Enter" || newExtension.current === null) {
            return;
        }

        function addNewExtension(newSettings: TrackingPatchData) {
            MainService.Directory.patch_tracking_directory(folder.id, newSettings)
            .then(() => {
                setSettings({
                    directory_id: folder.id,
                    ...newSettings
                } as TrackingData);

                setAdding(false);
            }).catch((error) => {
                console.log("Add new extension error:");
                console.log(error);
            });
        }

        function addToSettings(localSettings: TrackingData) {
            if (newExtension.current === null) {
                console.log("Just... How?...");

                return;
            }

            localSettings.file_extensions.push(newExtension.current.value);

            addNewExtension(localSettings);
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

    function removeExtension(index: number) {
        if (settings === null) {
            return;
        }

        settings.file_extensions.splice(index, 1);

        MainService.Directory.patch_tracking_directory(folder.id, settings)
        .then(() => {
            setSettings({
                directory_id: folder.id,
                keywords: settings.keywords,
                file_extensions: settings.file_extensions
            } as TrackingData);
        })
        .catch((exception) => {
            console.log("Remove extension error:");
            console.log(exception);
        });
    }

    return (
        <>
        <p>Формат файлов:</p>
        <div className="additional">
            { settings !== null && 
                settings.file_extensions.map(
                    (keyword, index) =>
                    <div className="extension" key={index}>
                        <p>{ keyword }</p>
                        <button onClick={() => { removeExtension(index) }}>x</button>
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
                        ref={ newExtension }
                    />
                :
                    <>+</>
                }
            </div>
        </div>
        </>
    );
}


export default ExtensionsComponent;
