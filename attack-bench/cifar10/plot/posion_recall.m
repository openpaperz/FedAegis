% Create the data matrix for label mappings 0(airplane)->1(automobile), 8(ship)->2(bird), and 5(dog)->9(truck).
%legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','FedAegis' };


data = [0.0,0.0,0.518,0.582;
0.0,0.0,0.589,0.662;
0.0,0.0,0.179,0.562;];

% Create legend labels.
legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','FedAegis' };

% colors = [222 82 83;174 199 232;255 187 120; 152 223 138]; % Red, green, and blue, respectively.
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
legend(legendLabels, 'FontWeight','bold', 'Location', 'northeast');
%Location=[0.74,0.78,0.1,0.1]);%Location=[0.75,0.75,0.1,0.1]


xticklabels({'airplane \rightarrow\newline automobile', 'ship \rightarrow bird', 'dog \rightarrow truck'});
% Set the X-axis ticks and labels.
set(gca, 'FontSize', 24, 'XTick', 1:3, 'FontName', 'Times New Roman', 'FontWeight', 'bold');


xtips1 = h(1).XEndPoints;
ytips1 = h(1).YEndPoints;
labels1 = string(h(1).YData);
text(xtips1, ytips1, labels1, 'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 24, 'FontName', 'Times New Roman', 'FontWeight', 'bold', 'Color', colors(1, :));
xtips2 = h(2).XEndPoints;
ytips2 = h(2).YEndPoints;
labels2 = string(h(2).YData);
text(xtips2, ytips2, labels2, 'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 24, 'FontName', 'Times New Roman', 'FontWeight', 'bold', 'Color', colors(2, :));

% Set the Y-axis tick range and spacing.
ylim([0 0.9]); % Adjust the limits as needed.
yticks(0:0.2:0.8); % Adjust the tick spacing as needed.

% Add the title and labels.
ylabel('Recall Rate', 'FontName', 'Times New Roman', 'FontWeight', 'bold');

fig = gcf;
fig.Position(4) = fig.Position(4) * 0.95;
% set(gcf, 'Position', [440 278 currentWidth 350])
% Display the figure.
grid off;
exportgraphics(gca, './image/cifar10_recall.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
