

async function get_db_names() {
  const optionBtn = document.querySelector("#selectButton");
  await fetch(document.URL + "api/db").then(response => response.json()).then(data => {
    for (const [id, db] of Object.entries(data)){
      const db_option = document.createElement("option");
      db_option.value = db;
      db_option.innerText = db.replace(".db", "");
      optionBtn.appendChild(db_option);
    }
  })
}

async function get_names(db_name ,amount,order,prior, limit, with_last_names, allow_existing_names, existing_names_only) {
  const nameContainer = document.querySelector("#NameContainer");
  nameContainer.innerHTML = "";
  await fetch(document.URL + "api/gen" + `?db_name=${db_name}&amount=${amount}&order=${order}&prior=${prior}&limit=${limit}&with_last_names=${with_last_names}&allow_existing_names=${allow_existing_names}&existing_names_only=${existing_names_only}`).then(response => response.json()).then(data => {
    for(const [id, name] of Object.entries(data)){
      const nameCard = document.createElement("div");
      nameCard.classList.add("nameCard")
      nameCard.innerText = name;
      nameContainer.appendChild(nameCard);
    }
  })
}


const nameButton = document.querySelector("#btn");
nameButton.addEventListener("click", () => {
  get_names(optionBtn.value, amountSelect.value, order.value,prior.value, limit.value, withLastNames.checked, allowExistingNames.checked, existing_names_only.checked)
})

const optionBtn = document.querySelector("#selectButton");
const amountSelect = document.querySelector("#amount");
const withLastNames = document.querySelector("#with_last_names");
const order = document.querySelector("#order");
const allowExistingNames = document.querySelector("#allow_existing_names");
const prior = document.querySelector("#Prior");
const limit = document.querySelector("#Limit");
const existing_names_only = document.querySelector("#existing_names_only")

get_db_names()

const themeTgl = document.querySelector("#themeToggle");
themeTgl.addEventListener("click", () => {
  document.documentElement.classList.toggle("dark-mode");
})

if(window.matchMedia("(prefers-color-scheme: dark)").matches){
  document.documentElement.classList.toggle("dark-mode");
}
