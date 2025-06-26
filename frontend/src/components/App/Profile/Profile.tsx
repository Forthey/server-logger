import React, { useContext } from "react";

import { context } from "../../../index";
import IUser from "../../../models/IUser";
import "./Profile.css";


interface User {
    user: IUser
    setUser: (user: IUser | null) => void    
}


interface Prop {
    content: User
}


function Profile({ content }: Prop) {
    const { user_store } = useContext(context);

    const statusTag:    string = content.user.is_superuser ? "Супер-админ" : "Администратор";
    const statusColor:  string = content.user.is_superuser ? "gold" : "white";
    
    return (
        <div id="profile">
            <h3>Ваша учетная запись:</h3>
            
            <p>Email: { content.user.email }</p>

            <p id="user-status">Статус: <span style={ { color: statusColor } }>{ statusTag }</span></p>

            <button onClick={ () => { user_store.logout().then(() => content.setUser(null)) } }>Выйти</button>
        </div>
    );
}


export default React.memo(Profile);
