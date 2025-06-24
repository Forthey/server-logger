import { useState } from "react"


interface Content {
    value:      string

    setValue:   (value: string) => void
}


interface Prop {
    placeholder:    string
    type:           string
    content:        Content

    validFunction:  (value: string) => string | null
};


export default function ValidField({ placeholder, type, content, validFunction }: Prop) {
    const [invalidText, setInvalidText] = useState<string | null>(null);

    console.log(`Rerender ValidField ${placeholder}`);

    return (
        <>
            <input
                type={ type }
                placeholder={ placeholder }
                onChange={ (event) => { content.setValue(event.target.value) } }
                defaultValue={ content.value }
                onBlur={ () => setInvalidText(validFunction(content.value)) }
            />

            <p style={ { opacity: invalidText === null ? 0 : 1 } }>{ invalidText || "" }</p>
        </>
    );
}
