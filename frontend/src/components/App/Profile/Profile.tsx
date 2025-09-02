import React, { useContext } from "react";

import { useNavigate } from "react-router-dom";

import { context } from "../../../index";
import "./Profile.css";


function Profile() {
    const navigate = useNavigate();

    const { user_store } = useContext(context);

    if (!user_store.is_auth) {
        return <></>;
    }
        
    const user = user_store.get_user();

    const statusTag:    string = user.is_superuser ? "Супер-админ" : "Администратор";
    const statusColor:  string = user.is_superuser ? "gold" : "white";
    
    return (
        <div id="profile">
            <h3>Ваша учетная запись:</h3>
            
            <p>Email: { user.email }</p>

            <p id="user-status">Статус: <span style={ { color: statusColor } }>{ statusTag }</span></p>

            { user.is_superuser &&
                <button onClick={ () => { navigate("/admin") } }>
                    Админ-панель
                </button>
            }

            <button onClick={ () => { user_store.logout().then(() => {
                navigate("/auth");
            }) } }>Выйти</button>
        </div>
    );
}


export default React.memo(Profile);
