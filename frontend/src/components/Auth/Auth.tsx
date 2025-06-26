import { useContext, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import ValidField from "./ValidFiled";
import { context } from "../../index";
import { validate_email, validate_password } from "../../utils/validation";
import LogoModel from "./LogoModel";
import "./Auth.css";


export default function Auth() {
    const navigate = useNavigate();

    const { user_store } = useContext(context);
    
    useEffect(() => {
        if (user_store.is_auth) {
            navigate("/")
        }
    }, [user_store.is_auth, navigate]);

    const [email, setEmail]         = useState<string>("");
    const [password, setPassword]   = useState<string>("");

    const [globalError, setGlobalError] = useState<string | null>(null);

    function clearFields(all?: boolean) {
        if (all) {
            setGlobalError(null);
        }

        setEmail("");
        setPassword("");
    }

    function sendAuthRequest() {
        user_store.login(email, password).then((result) => {
            if (result !== null) {
                setGlobalError(result);
                return;
            }

            clearFields(true);
        });
    }

    return (
        <div id="auth">
            <div id="auth-container">
                <div id="logo-model-container">
                    <LogoModel/>
                </div>
                <div id="auth-form">
                    <div>
                        <h2>Авторизация</h2>
                    
                        <div id="auth-form-elements">
                            <ValidField
                                type="email"
                                placeholder="email"
                                content={ { value: email, setValue: setEmail } }
                                validFunction={ validate_email }
                            />

                            <ValidField
                                type="password"
                                placeholder="password"
                                content={ { value: password, setValue: setPassword } }
                                validFunction={ validate_password }
                            />

                            <button onClick={ sendAuthRequest }>Войти</button>
                        </div>
                    </div>
                    
                    <p>{ globalError || "" }</p>
                </div>
            </div>
        </div>
    );
}
