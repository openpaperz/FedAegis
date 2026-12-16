% Create the data matrix.


data = [85.47,86.15,85.8,86.94;
0.1521,0.07592,0.1234,0.847;
0.846,0.9237,0.8754,0.02166;];
dp = [76.5; 0.2584; 0.7162];
data = [data, dp];
data(1, :) = data(1, :) / 100;
data(3, :) = 1 - data(3, :);

% Create legend labels.
legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','FedAegis', 'DP-BREM' };

% colors = [222 82 83; 174 199 232; 255 187 120; 152 223 138]; % Red, green, and blue, respectively.
colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;
77   77   77;];
colors = colors/255;

% Create the bar chart.
h = bar(data);

for i = 1:numel(h)
    h(i).FaceColor = colors(i, :);
end

% Configure the legend.
legend(legendLabels, 'FontWeight','bold','Location','north', 'NumColumns', 2);%Location=[0.75,0.75,0.1,0.1]
%legend(legendLabels, 'Interpreter', 'latex','FontSize',10,'FontWeight','bold','Location','best');
xticklabels({'C-Acc', 'R-Acc', '1 - ASR'});
% Set the X-axis ticks and labels.
set(gca, 'FontSize', 24, 'XTick', 1:3, 'FontName', 'Times New Roman', 'FontWeight', 'bold');

% Set the Y-axis tick range and spacing.
ylim([0 1.2]); % Adjust the limits as needed.
yticks(0:0.2:1); % Adjust the tick spacing as needed.

% Add the title and labels.

ylabel('Accuracy and Performance', 'FontName', 'Times New Roman');

% Display the figure.
grid off;
exportgraphics(gca, './image/mnist_backdoor.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
