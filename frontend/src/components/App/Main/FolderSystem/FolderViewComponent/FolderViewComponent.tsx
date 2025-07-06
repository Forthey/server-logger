import { Event } from "../../../../../models/response/MainResponse";


interface Prop {
    log: Event
}


function FolderViewComponent({ log }: Prop) {
    const date = new Date(log.created_at);

    return (
        <div className="log">
            <div>
                <p>[ {"line "} { log.line_number } ]</p>
                {"->"}
                <p>[ {"substring: "} { log.keyword } ]</p>
                {"|"}
                <p>[ {"log datetime: "} { date.toLocaleTimeString() } { date.toLocaleDateString() } ]</p>
            </div>
            <div>
                { log.line }
            </div>
        </div>
    );
}


export default FolderViewComponent;
