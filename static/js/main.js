function updateElements() {
    radioBtn = document.getElementsByClassName("radio_select_item_value");
    for(elem of radioBtn) {
        idName = elem.id + "-content";
        divContainer = document.getElementById(idName);

        if (elem.checked){
            divContainer.classList.remove("radio_select_item");
            divContainer.classList.add("radio_select_item_selected");
        }
        else {
            divContainer.classList.add("radio_select_item");
            divContainer.classList.remove("radio_select_item_selected");
        }
    }
}

function setupElements() {
    // Setup container
    radioDiv = document.getElementsByClassName("participants-radio");
    for(elem of radioDiv) {
        // Get the onclick
        elem.addEventListener("click", function(event){
                // Get the corresponding radio
                idName = event.target.id
                idName = idName.substring(0, idName.length - 8)
                if (idName != "") {
                    radioBtn = document.getElementById(idName);
                    if (radioBtn != null) {
                        radioBtn.checked = true;
                    }
                }
                updateElements();
            }, true
        );
    }

    radioDiv = document.getElementsByClassName("timeslot-radio");
    for(elem of radioDiv) {
        // Get the onclick
        elem.addEventListener("click", function(event){
                // Get the corresponding radio
                idName = event.target.id
                idName = idName.substring(0, idName.length - 8)
                if (idName != "") {
                    radioBtn = document.getElementById(idName);
                    if (radioBtn != null) {
                        radioBtn.checked = true;
                    }
                }
                updateElements();
            }, true
        );
    }

    updateElements();
}