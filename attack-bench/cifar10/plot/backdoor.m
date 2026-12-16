% Create the data matrix.


data = [45.76,46.43,54.32,56.39;
0.036,0.03978,0.1777,0.4316;
0.9262,0.9196,0.6683,0.1574;];
data(1, :) = data(1, :) / 100;
data(3, :) = 1 - data(3, :);

% Create legend labels.
legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','FedAegis' };

% colors = [222 82 83; 174 199 232; 255 187 120; 152 223 138]; % Red, green, and blue, respectively.
colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;];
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
ylim([0 1.1]); % Adjust the limits as needed.
yticks(0:0.2:1); % Adjust the tick spacing as needed.

% Add the title and labels.
ylabel('Accuracy and Performance', 'FontName', 'Times New Roman');

% Display the figure.
grid off;
exportgraphics(gca, './image/cifar10_backdoor.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
