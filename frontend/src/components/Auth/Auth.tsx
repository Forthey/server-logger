import { useContext, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import ValidField from "./ValidFiled";
import { context } from "../../index";
import { validate_email, validate_password } from "../../utils/validation";
import LogoModel from "./LogoModel";
import "../Animation/Animation.css";
import "./Auth.css";


export interface InputData {
    content:    string
    isValid:    boolean
}


export default function Auth() {
    const navigate = useNavigate();

    const { user_store } = useContext(context);
    
    useEffect(() => {
        if (user_store.is_auth) {
            navigate("/")
        }
    }, [user_store.is_auth, navigate]);

    const [emailData, setEmail]         = useState<InputData>({ content: "", isValid: false });
    const [passwordData, setPassword]   = useState<InputData>({ content: "", isValid: false });

    const [isLoading, setLoading]       = useState<boolean>(false);
    const [globalError, setGlobalError] = useState<string | null>(null);

    function clearFields(all?: boolean) {
        if (all) {
            setGlobalError(null);
        }

        setEmail({ content: "", isValid: false });
        setPassword({ content: "", isValid: false });
    }

    function sendAuthRequest() {
        setLoading(true);

        user_store.login(emailData.content, passwordData.content).then((result) => {
            if (result !== null) {
                setGlobalError(result);
                setLoading(false);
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
                    { isLoading && 
                        <div className="loading">
                            <div className="loader"></div>
                        </div> 
                    }
                    <div className={ isLoading ? "blur" : "" }>
                        <h2>Авторизация</h2>
                    
                        <div id="auth-form-elements">
                            <ValidField
                                type="email"
                                placeholder="email"
                                content={ { value: emailData, setValue: setEmail } }
                                validFunction={ validate_email }
                            />

                            <ValidField
                                type="password"
                                placeholder="password"
                                content={ { value: passwordData, setValue: setPassword } }
                                validFunction={ validate_password }
                            />

                            <button disabled={!(emailData.isValid && passwordData.isValid)} onClick={ sendAuthRequest }>Войти</button>
                        </div>
                    </div>
                    
                    <p>{ globalError || "" }</p>
                </div>
            </div>
        </div>
    );
}
