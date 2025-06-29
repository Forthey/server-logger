import { Directory } from "../../../../../models/response/MainResponse";


interface Prop {
    folders: Directory[]

    setSelected: (server: null) => void
}


export default function FolderComponent({ folders, setSelected }: Prop) {
    return (
        <>
        <header>
            <button onClick={ () => setSelected(null) }>
                Назад
            </button>
        </header>
        </>
    );
}
