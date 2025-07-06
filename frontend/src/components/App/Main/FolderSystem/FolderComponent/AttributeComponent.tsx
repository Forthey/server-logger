import { useState, KeyboardEvent, useRef } from "react";

import { Directory, TrackingData, TrackingPatchData } from "../../../../../models/response/MainResponse";
import MainService from "../../../../../services/MainService";


interface Prop {
    settings:       TrackingData | null
    attribute:      "keywords" | "file_extensions" 
    folder:         Directory

    setLoading:     (value: boolean) => void
    setSettings:    (value: TrackingData | null) => void
}


function AttributeComponent({ attribute, folder, settings, setLoading, setSettings }: Prop) {
    const [isAdding, setAdding] = useState<boolean | null>(null);

    const newAttribute = useRef<HTMLInputElement>(null);

    function handleKeyDown(event: KeyboardEvent<HTMLInputElement>) {
        if (event.key !== "Enter" || newAttribute.current === null) {
            return;
        }

        const localSettings = structuredClone(settings);

        function addNewAttribute(newSettings: TrackingPatchData, loading: boolean) {
            if (!loading) {
                setLoading(true);
            }

            MainService.Directory.patch_tracking_directory(folder.id, newSettings)
            .then(() => {
                setSettings({
                    directory_id: folder.id,
                    ...newSettings
                } as TrackingData);

                setAdding(false);
            }).catch((error) => {
                console.log(`Add new ${attribute} error:`);
                console.log(error);
            }).finally(() => {
                if (!loading) {
                    setLoading(false);
                }
            });
        }

        function addToSettings(localSettings: TrackingData, loading: boolean = false) {
            if (newAttribute.current === null) {
                console.log("Just... How?...");

                return;
            }

            localSettings[attribute].push(newAttribute.current.value);

            addNewAttribute(localSettings, loading);
        }

        if (localSettings === null) {
            const newSettings = {
                directory_id: folder.id,
                keywords: [],
                file_extensions: []
            } as TrackingData;
            
            setLoading(true);

            MainService.Directory.track_directory(newSettings)
            .then(() => {
                addToSettings(newSettings, true);
            })
            .catch((exception) => {
                console.log("Track dir error:");
                console.log(exception);
            })
            .finally(() => {
                setLoading(false);
            });

            return;
        }
        

        addToSettings(localSettings);
    }

    function removeAttribute(index: number) {
        if (settings === null) {
            return;
        }

        const localSettings = structuredClone(settings) as TrackingPatchData;
        localSettings[attribute].splice(index, 1);
        
        setLoading(true);

        MainService.Directory.patch_tracking_directory(folder.id, localSettings)
        .then(() => {
            setSettings({
                directory_id: folder.id,
                keywords: localSettings.keywords,
                file_extensions: localSettings.file_extensions
            } as TrackingData);
        })
        .catch((exception) => {
            console.log(`Remove ${attribute} error:`);
            console.log(exception);
        })
        .then(() => {
            setLoading(false);
        });
    }

    return (
        <>
        <p>{ attribute }:</p>
        <div className="additional">
            { settings !== null && 
                settings[attribute].map(
                    (attrValue: string, index: number) =>
                    
                    <div key={index}>
                        <p>{ attrValue }</p>
                        <button onClick={() => { removeAttribute(index) }}>x</button>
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
                        ref={ newAttribute }
                    />
                :
                    <>+</>
                }
            </div>
        </div>
        </>
    );
}


export default AttributeComponent;
