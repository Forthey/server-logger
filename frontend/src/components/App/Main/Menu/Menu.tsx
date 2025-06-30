import { JSX, useContext, useEffect, useState } from "react";

import Play from "../../../icons/Play";
import { context } from "../../../..";
import "../../../Animation/Animation.css";
import "./Menu.css";


interface Prop {
    MainRender:         JSX.Element
    currentPageLength:  number

    letEffectFunction:  (page: number, limit: number) => void
}


export default function Menu({ MainRender, currentPageLength, letEffectFunction }: Prop) {
    const { user_store } = useContext(context);
    
    const [isLoading, setLoading]   = useState<boolean>(true);
    const [page, setPage]           = useState<number>(1);

    const limit = 10;

    useEffect(() => {
        try {
            letEffectFunction(page, limit);
        } catch (error) {
            if (error instanceof Error && error.message === "401") {
                user_store.refresh().then(() => {
                    letEffectFunction(page, limit);
                });
            }

            throw error;
        }
        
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
