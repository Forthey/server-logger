import { JSX, useEffect, useState } from "react";

import Play from "../../../icons/Play";
import "../../../Animation/Animation.css";
import "./Menu.css";


interface Prop {
    limit:              number
    currentPageLength:  number
    MainRender:         JSX.Element

    letEffectFunction:  (page: number, limit: number) => void
}


export default function Menu({ limit, MainRender, currentPageLength, letEffectFunction }: Prop) {
    const [isLoading, setLoading]   = useState<boolean>(true);
    const [page, setPage]           = useState<number>(1);

    useEffect(() => {
        letEffectFunction(page, limit);
        
        setLoading(false);
    }, [page, ]);

    return (
        <>
        { isLoading &&
            <div className="loading">
                <div className="loader"></div>
            </div>
        }

        <div id="menu-content" className={ isLoading ? "blur" : "" }>
            <div id="menu-content-container">
                { MainRender }
            </div>
            
            <footer>
                <button disabled={ page === 1 } onClick={ () => { 
                    setPage(page === 1 ? page : page - 1);
                    setLoading(true); 
                } }><Play/></button>

                <p>{ page }</p>

                <button disabled={ currentPageLength !== limit } onClick={ () => { 
                    setPage(currentPageLength === limit ? page + 1 : page);
                    setLoading(true);
                } }><Play/></button>
            </footer>
        </div>
        </>
    );
}
