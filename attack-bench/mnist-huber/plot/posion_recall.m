% Create the data matrix for label mappings 0->1, 8->2, and 4->9.
%legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','FedAegis' };

data = [0.0000,0.0000,0.0000,0.7592;
0.0388,0.0417,0.0000,0.5145;
0.0248,0.0297,0.0921,0.4396;];

dp = [0.0000;0.6812;0.0168];
% 0->1 accuracy=11.8900,recall=0.0000
% 2->4 accuracy=11.8800,recall=0.6812
% 3->5 accuracy=11.8800,recall=0.0168
data = [data, dp];

% Create legend labels.
legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','FedAegis', 'DP-BREM' };

% colors = [222 82 83;174 199 232;255 187 120; 152 223 138]; % Red, green, and blue, respectively.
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
lgd = legend(legendLabels, 'FontWeight','bold');
lgd.Position = [0.635, 0.66, 0.25, 0.20];
%Location=[0.74,0.78,0.1,0.1]);%Location=[0.75,0.75,0.1,0.1]

xticklabels({'0 \rightarrow 1', '2 \rightarrow 4', '3 \rightarrow 5'});
% Set the X-axis ticks and labels.
set(gca, 'FontSize', 24, 'XTick', 1:3, 'FontName', 'Times New Roman', 'FontWeight', 'bold');

% Add numeric labels, displaying only zero values.
for i = 1:numel(h)
    xtips = h(i).XEndPoints;
    ytips = h(i).YEndPoints;
    ydata = h(i).YData;
    for j = 1:length(ydata)
        if ydata(j) == 0
            text(xtips(j), ytips(j), '0', 'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 20, 'FontName', 'Times New Roman', 'FontWeight', 'bold', 'Color', colors(i, :));
        end
    end
end

% Set the Y-axis tick range and spacing.
ylim([0 0.9]); % Adjust the limits as needed.
yticks(0:0.2:0.8); % Adjust the tick spacing as needed.

% Add the title and labels.

ylabel('Recall Rate', 'FontName', 'Times New Roman', 'FontWeight', 'bold');

% Display the figure.
grid off;
exportgraphics(gca, './image/mnist_huber_recall.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
