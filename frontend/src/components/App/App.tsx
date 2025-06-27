import { useContext, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { context } from "../../index";
import IUser from "../../models/IUser";
import Profile from "./Profile/Profile";
import Menu from "./Menu/Menu";
import "./App.css";


function App() {
  const navigate = useNavigate();

  const { user_store } = useContext(context);

  const [user, setUser] = useState<IUser | null>(null);
  
  useEffect(() => {
      user_store.refresh().then(() => {
          if (!user_store.is_auth) {
              navigate("/auth");
          }

          setUser(user_store.get_user());
      });
  }, [user_store, user_store.is_auth, navigate]);

  if (user === null) {
    return <></>;
  }

  return (
    <div id="app-container">
      <Profile content={ { user: user, setUser: setUser } }/>
      <Menu/>
    </div>
  );
}

export default App;
