import { ChangeEvent, useState } from "react"

import InputData from "./InputData";
import "./ValidField.css";


interface Content {
    value:      InputData

    setValue:   (value: InputData) => void
}


interface Prop {
    placeholder:    string
    type:           string
    content:        Content

    validFunction:  (value: string) => string | null
};


export default function ValidField({ placeholder, type, content, validFunction }: Prop) {
    const [invalidText, setInvalidText] = useState<string | null>(null);

    function validText(current?: InputData) {
        let processing: InputData = current || content.value;
        
        const verdict = validFunction(processing.content);

        processing.isValid = verdict === null;

        setInvalidText(verdict);
        content.setValue(processing);
    }
    
    function handleInput(event: ChangeEvent<HTMLInputElement>) {
        const value = event.target.value;

        let current: InputData = {
            ...content.value
        };

        if (!value.includes(' ')) {
            current.content = value;
        }

        validText(current);
    }

    return (
        <>
            <input
                // for some unknown reason, when the type is "email",
                // when the user tries to enter a space, it is physically entered,
                // but is not displayed in the event.target.value of the onInput/onChange events
                
                className="valid-field"

                type={ type === "email" ? "text" : type }
                placeholder={ placeholder }
                value={ content.value.content }
                onInput={ handleInput }
                formNoValidate={ true }
            />

            <p className="valid-p" style={ { opacity: invalidText === null ? 0 : 1 } }>
                { invalidText || "" }
            </p>
        </>
    );
}
