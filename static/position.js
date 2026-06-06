
/*
Multiline comment
*/
function loadData(callback){
    $.get("/api/data/const", callback)
    .done(callback)
    .fail(function(error) {
        console.error("Error loading data:", error);
        // Handle the error appropriately, e.g., show an error message to the user.
    });
}

/*
Obtenining the time
*/
const currentDate = new Date();

const currentDayOfMonth = currentDate.getDate();
const currentMonth = currentDate.getMonth(); // Be careful! January is 0, not 1
const currentYear = currentDate.getFullYear();

const dateString = currentDayOfMonth + "-" + (currentMonth + 1) + "-" + currentYear;




function drawBasic(data) {

        var data_array = JSON.parse(data);

        for (let i = 0; i < data_array.length ; i++){
        if (data_array[i][0] == "GP"){   data_array[i].push('green')
                console.log('aqui')
        } else if(data_array[i][0] == "GA"){   data_array[i].push('blue')
        } else if(data_array[i][0] == "GB"){   data_array[i].push('yellow')
        } else if(data_array[i][0] == "GL"){   data_array[i].push('red')
        }
        }
        data_array = [['Constelación', 'Número de satélites', { role: 'style' }]].concat(data_array);
        console.log(data_array)

        var datap = google.visualization.arrayToDataTable(data_array);

        var chart = new google.visualization.ColumnChart(
        document.getElementById('chart_div'));


        var options = {
            title: 'Satélites a  '  + dateString,
            subtitle: dateString,
            hAxis: {
            title: 'Constelación',
            format: 'ID',
            },
           vAxis: {
               title: 'Número de satélites',

                viewWindow: {
                min: [0],
                max: [20]
               }
            },
            width: 1200,
            height: 600

        };
        chart.draw(datap, options);

    }


function setupPage(){
    loadData(drawBasic);
    setTimeout(setupPage, 2000);
}

google.charts.load('current', {packages: ['corechart', 'bar']});
google.charts.setOnLoadCallback(setupPage);
