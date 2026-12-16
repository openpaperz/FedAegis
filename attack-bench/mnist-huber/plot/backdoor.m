% Create the data matrix.


data = [7.58,7.63,10.24,56.1;
0.08235,0.07456,0.08923,0.4626;
0.000564,0.0003384,0.01433,0.02358;];
dp = [11.89; 0.1147; 0.02459];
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
legend(legendLabels, 'FontWeight','bold','Location','northwest');%Location=[0.75,0.75,0.1,0.1]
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
exportgraphics(gca, './image/mnist_huber_backdoor.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
