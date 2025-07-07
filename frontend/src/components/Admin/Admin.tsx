import { useContext, useEffect, useState } from "react";

import { useNavigate } from "react-router-dom";

import UserComponent from "./UserComponent/UserComponent";
import AuthService from "../../services/AuthService";
import UserForm from "./UserForm/UserForm";
import IUser from "../../models/User";
import Arrow from "../icons/Arrow";
import { context } from "../..";
import "../Animation/Animation.css";
import "./Admin.css";


enum State {
    Undefined = 0,
    Verify,
    Ready,
    Refresh,
}


function Admin() {
    const navigate = useNavigate();

    const { user_store } = useContext(context);

    const [isAdding, setAdding] = useState<boolean>(false);
    const [state, setState]     = useState<State>(State.Undefined);
    const [users, setUsers]     = useState<IUser[]>([]);

    function RefreshUser() {
        user_store.refresh().then(() => {
            if (!user_store.is_auth) {
                console.log("Admin-panel: проблемы с авторизацией");
                navigate("/auth");
            } else {
                setState(State.Verify);
            }
        });
    }

    function GetUsers() {
        AuthService.all().then((response) => {
            setUsers(response.data);
            setState(State.Ready);
        }).catch(() => {
            console.log("Admin-panel: проблемы с получением пользователей");
            navigate("/");
        });
    }

    useEffect(() => {
        switch (state) {
            case State.Undefined:
                RefreshUser();
                break;
            case State.Verify:
            case State.Refresh:
                GetUsers();
                break;
        }
    }, [state]);

    return (
        <>
        { state !== State.Ready &&
            <div className="loading">
                <div className="loader"></div>
            </div>
        }

        <div id="register-form-container" style={ { visibility: isAdding ? "visible" : "hidden" } }>
            { isAdding &&
                <div>
                    <UserForm setAdding={setAdding} refresh={() => { setState(State.Refresh) }}/>
                </div>
            }
        </div>

        <div id="admin-container">
            <div id="admin" className={state !== State.Ready || isAdding ? "blur" : ""}>
                <div>
                    <button onClick={ () => navigate("/") }>
                        <Arrow/>
                    </button>

                    <button onClick={() => { setAdding(true) }}>Добавить</button>
                </div>
                
                <div className="custom-scrollbar">
                    {
                        users.map((user) =>
                            <UserComponent
                                id={user_store.get_user().id}
                                user={user}

                                refresh={() => { setState(State.Refresh) }}
                            />)
                    }
                </div>
            </div>
        </div>
        </>
    );
}


export default Admin;
