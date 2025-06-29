import { useContext, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { context } from "../../index";
import Profile from "./Profile/Profile";
import Main from "./Main/Main";
import "./App.css";


function App() {
  const navigate = useNavigate();

  const { user_store } = useContext(context);

  const [isLoading, setLoading] = useState<boolean>(true);
  
  useEffect(() => {
      user_store.refresh().then(() => {
        console.log(`test: ${user_store.is_auth}`);

        if (!user_store.is_auth) {
            navigate("/auth");
        } else {
          setLoading(false);
        }
      });
  }, [user_store, user_store.is_auth, navigate]);

  if (!user_store.is_auth || isLoading) {
    return <></>;
  }
  
  const user = user_store.get_user();

  return (
    <div id="app-container">
      <Profile/>
      <Main/>
    </div>
  );
}

export default App;
